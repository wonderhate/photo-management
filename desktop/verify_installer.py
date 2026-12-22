"""Install, upgrade and uninstall the real installer using only isolated test data."""
import argparse
import json
from contextlib import closing
import hashlib
import sqlite3
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import winreg

from backend.app.migrations import SCHEMA_VERSION
from backend.version import VERSION

ROOT = Path(__file__).resolve().parents[1]
KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\{BCED57B5-7474-45C9-9D1A-0EC27E2E80F5}_is1"


def registration() -> dict[str, str] | None:
    for hive in (winreg.HKEY_CURRENT_USER,winreg.HKEY_LOCAL_MACHINE):
        for view in (winreg.KEY_WOW64_64KEY,winreg.KEY_WOW64_32KEY):
            try:entry=winreg.OpenKey(hive,KEY,access=winreg.KEY_READ|view)
            except FileNotFoundError:continue
            with entry:
                try:return {name:winreg.QueryValueEx(entry,name)[0] for name in ('InstallLocation','DisplayVersion')}
                except FileNotFoundError:
                    raise RuntimeError('An incomplete installed registration exists; use a separate Windows test account.') from None
    return None


def authenticode(path: Path) -> dict:
    shell = shutil.which('pwsh') or shutil.which('powershell')
    if not shell:
        raise RuntimeError('PowerShell is required for Authenticode verification.')
    script = ("$ErrorActionPreference='Stop'; [Console]::OutputEncoding=[Text.Encoding]::UTF8; "
              "Import-Module Microsoft.PowerShell.Security; "
              "$signature=Get-AuthenticodeSignature -LiteralPath $env:PHOTO_SIGNATURE_TARGET; "
              "[pscustomobject]@{Status=[string]$signature.Status;Subject=$signature.SignerCertificate.Subject;"
              "Thumbprint=$signature.SignerCertificate.Thumbprint} | ConvertTo-Json -Compress")
    output = subprocess.check_output([shell,'-NoProfile','-NonInteractive','-Command',script],
        text=True,encoding='utf-8-sig',creationflags=subprocess.CREATE_NO_WINDOW,
        env=os.environ|{'PHOTO_SIGNATURE_TARGET':str(path)})
    return json.loads(output)


def require_valid_signature(path: Path) -> None:
    signature = authenticode(path)
    assert signature.get('Status') == 'Valid' and signature.get('Thumbprint'), (path,signature)
    print(f'Authenticode: {path.name} Valid; {signature.get("Subject", "unknown publisher")}')


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b''):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('installer',type=Path)
    parser.add_argument('--previous-installer',type=Path)
    parser.add_argument('--previous-version')
    parser.add_argument('--previous-sha256')
    parser.add_argument('--require-signatures',action='store_true')
    options = parser.parse_args()
    if bool(options.previous_installer) != bool(options.previous_version and options.previous_sha256):
        parser.error('--previous-installer, --previous-version and --previous-sha256 must be supplied together.')
    installer = options.installer.resolve()
    previous = options.previous_installer.resolve() if options.previous_installer else None
    assert registration() is None, 'An installed copy exists; use a separate Windows test account.'
    if previous:
        actual = file_sha256(previous)
        assert actual == options.previous_sha256.lower(), f'Previous installer SHA-256 mismatch: {actual}'
    if options.require_signatures:
        require_valid_signature(installer)
    test_root = ROOT / '.test-artifacts'
    test_root.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='installer-', dir=test_root) as folder:
        work = Path(folder)
        install = work / 'application'
        data = work / 'data'
        data.mkdir()
        sentinel = data / 'preserve.txt'
        sentinel.write_text('User data must survive upgrade and uninstall.')
        group = 'Photo Collection verification-' + work.name
        shortcuts = Path(os.environ['APPDATA']) / 'Microsoft/Windows/Start Menu/Programs' / group
        args = ['/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART', '/SP-', '/DIR=' + str(install), '/GROUP=' + group]
        config = install / 'library-config.json'
        saved = None
        current_installed = False
        original = work / 'synthetic-original.jpg'
        original.write_bytes(b'synthetic source whose bytes must survive installation')
        original_hash = hashlib.sha256(original.read_bytes()).hexdigest()
        def run(command: list[str]) -> None:
            subprocess.run(command, check=True, timeout=180, creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            initial = previous or installer
            run([str(initial), *args, '/LOG=' + str(work / 'install.log')])
            entry = registration()
            expected_initial_version = options.previous_version if previous else VERSION
            assert entry and Path(entry['InstallLocation']) == install and entry['DisplayVersion'] == expected_initial_version, entry
            current_installed = previous is None
            exe = install / 'PhotoCollection.exe'
            uninstaller = install / 'unins000.exe'
            assert exe.is_file() and len(list(shortcuts.glob('*.lnk'))) == 2
            assert not (install / 'library-config.json').exists(), 'Private build configuration was distributed'
            if current_installed and options.require_signatures:
                require_valid_signature(exe)
                require_valid_signature(uninstaller)
            config.write_text(json.dumps({'data_dir': str(data), 'scan_paths': []}), encoding='utf-8')
            saved = config.read_bytes()
            seed_env=os.environ|{'PHOTO_DATA_DIR':str(data),'PHOTO_LIBRARY_CONFIG':str(work/'seed-config.json'),
                'PHOTO_MODELS_DIR':str(work/'models'),'PHOTO_EXPORT_DIR':str(work/'exports'),'PHOTO_AUTOLOAD_AI':'0'}
            env = seed_env | {'LOCALAPPDATA': str(work / 'profile')}
            previous_schema = None
            if previous:
                previous_status = work / 'previous-window.json'
                subprocess.run([str(exe), '--window-check', '--status-file', str(previous_status)], env=env, check=True, timeout=90, creationflags=subprocess.CREATE_NO_WINDOW)
                assert json.loads(previous_status.read_text())['window_loaded'] is True, 'Previous native window did not load'
                with closing(sqlite3.connect(data/'library.db')) as db:
                    previous_schema = db.execute('PRAGMA user_version').fetchone()[0]
                    assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
                print(f'Installer: pinned {expected_initial_version} installation and actual previous application PASS')
            else:
                # A previous-schema synthetic library exercises the application's
                # startup migration after installation, not only an unrelated sentinel.
                subprocess.run([sys.executable,'-c',
                    "from backend.app.models import initialize; initialize(); import sqlite3,sys; "
                    "c=sqlite3.connect(sys.argv[1]); c.execute('DROP TABLE vision_assets'); "
                    "c.execute('PRAGMA user_version=27'); c.commit(); c.close()",str(data/'library.db')],
                    cwd=ROOT,env=seed_env,check=True,timeout=60,creationflags=subprocess.CREATE_NO_WINDOW)
            old_database=(data/'library.db').read_bytes()
            run([str(installer), *args, '/LOG=' + str(work / 'upgrade.log')])
            entry = registration()
            assert entry and Path(entry['InstallLocation']) == install and entry['DisplayVersion'] == VERSION, entry
            current_installed = True
            assert config.read_bytes() == saved and sentinel.is_file() and (data/'library.db').read_bytes()==old_database, 'Upgrade replaced user data/configuration'
            if options.require_signatures:
                require_valid_signature(exe)
                require_valid_signature(uninstaller)
            run([sys.executable, str(ROOT / 'desktop/verify_package.py'), str(exe)])
            status = work / 'window.json'
            subprocess.run([str(exe), '--window-check', '--status-file', str(status)], env=env, check=True, timeout=90, creationflags=subprocess.CREATE_NO_WINDOW)
            assert json.loads(status.read_text())['window_loaded'] is True, 'Native window did not load'
            with closing(sqlite3.connect(data/'library.db')) as db:
                assert db.execute('PRAGMA user_version').fetchone()[0]==SCHEMA_VERSION
                assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
            backups=list((data/'backups').glob('*.db'))
            if previous is None:
                assert len(backups)==1
            backup_schema = previous_schema if previous_schema is not None else 27
            for backup in backups:
                with closing(sqlite3.connect(backup)) as db:
                    assert db.execute('PRAGMA user_version').fetchone()[0]==backup_schema
                    assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
            assert hashlib.sha256(original.read_bytes()).hexdigest()==original_hash
            upgrade = f'{expected_initial_version} to {VERSION}' if previous else f'{VERSION} overwrite'
            print(f'Installer: installation, shortcuts, preserved configuration, {upgrade} upgrade and actual application PASS')
        finally:
            entry = registration()
            if entry:
                assert Path(entry['InstallLocation']) == install, 'Refusing to uninstall an unrelated copy'
                if current_installed and options.require_signatures:
                    require_valid_signature(install / 'unins000.exe')
                run([str(install / 'unins000.exe'), '/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART', '/LOG=' + str(work / 'uninstall.log')])
                for _ in range(100):
                    if registration() is None and not (install / 'PhotoCollection.exe').exists():
                        break
                    time.sleep(.1)
            assert registration() is None and not (install / 'PhotoCollection.exe').exists()
            assert not shortcuts.exists(), 'Start menu entries were left behind'
            if saved is not None:
                assert config.read_bytes() == saved and sentinel.is_file(), 'Uninstall removed user data/configuration'
                assert (data/'library.db').is_file() and hashlib.sha256(original.read_bytes()).hexdigest()==original_hash
            # Inno's temporary uninstaller can still hold its log after removing the registration.
            for _ in range(200):
                try:
                    (work / 'uninstall.log').unlink(missing_ok=True)
                    break
                except PermissionError:
                    time.sleep(.1)
            else:
                raise TimeoutError('Uninstaller has not released its test log')
            print('Installer: uninstall removes application and shortcuts, keeps configuration and data PASS')
            assert work.resolve().parent == test_root.resolve(), 'Cleanup must stay inside test artifacts'
            # Test paths plus WebView2 cache names can exceed Windows' legacy 260-character limit.
            cleanup_path = '\\\\?\\' + str(work.resolve())
            for _ in range(150):
                try:
                    shutil.rmtree(cleanup_path)
                    break
                except OSError:
                    time.sleep(.2)
            else:
                raise TimeoutError('Test WebView2 cache is still in use')


if __name__ == '__main__':
    main()
