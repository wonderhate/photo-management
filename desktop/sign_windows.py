"""Sign Windows executables with a PFX and verify their Authenticode signatures."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess


DEFAULT_TIMESTAMP_URL = 'http://timestamp.digicert.com'


def find_signtool(explicit: Path | None = None) -> Path:
    if explicit is not None:
        path = explicit.expanduser().resolve(strict=True)
        if not path.is_file():
            raise ValueError(f'Sign tool is not a file: {path}')
        return path
    discovered = shutil.which('signtool.exe') or shutil.which('signtool')
    if discovered:
        return Path(discovered).resolve()
    candidates = []
    for variable in ('ProgramFiles(x86)', 'ProgramFiles'):
        base = os.environ.get(variable)
        if not base:
            continue
        for kit in ('10', '11'):
            bin_dir = Path(base) / 'Windows Kits' / kit / 'bin'
            candidates.extend(bin_dir.glob('[0-9]*/x64/signtool.exe'))
            candidates.extend(bin_dir.glob('[0-9]*/x86/signtool.exe'))
    def sort_key(path: Path) -> tuple:
        try:
            version = tuple(int(part) for part in path.parent.parent.name.split('.'))
        except ValueError:
            version = (0,)
        return version, path.parent.name.lower() == 'x64'
    if candidates:
        return max(candidates, key=sort_key).resolve()
    raise RuntimeError('Windows SDK signtool.exe was not found; install the Windows SDK signing tools.')


def run(command: list[str]) -> None:
    creationflags = subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
    subprocess.run(command, check=True, timeout=180, creationflags=creationflags)


def executable(path: Path) -> Path:
    resolved = path.expanduser().resolve(strict=True)
    if not resolved.is_file() or resolved.suffix.lower() != '.exe':
        raise ValueError(f'Authenticode signing requires an existing .exe file: {resolved}')
    return resolved


def verify_file(path: Path, signtool: Path) -> Path:
    resolved = executable(path)
    run([str(signtool), 'verify', '/pa', str(resolved)])
    print(f'Authenticode signature valid: {resolved}')
    return resolved


def sign_file(path: Path, signtool: Path, certificate: Path, password: str, timestamp_url: str) -> None:
    resolved = executable(path)
    pfx = certificate.expanduser().resolve(strict=True)
    if not pfx.is_file():
        raise ValueError(f'Signing certificate is not a file: {pfx}')
    run([str(signtool), 'sign', '/fd', 'sha256', '/f', str(pfx), '/p', password,
         '/tr', timestamp_url, '/td', 'sha256', str(resolved)])
    verify_file(resolved, signtool)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('files', nargs='*', type=Path)
    parser.add_argument('--certificate', default=os.environ.get('PHOTO_SIGNING_CERTIFICATE'))
    parser.add_argument('--password-variable', default='PHOTO_SIGNING_PASSWORD')
    parser.add_argument('--timestamp-url', default=os.environ.get('PHOTO_SIGNING_TIMESTAMP_URL', DEFAULT_TIMESTAMP_URL))
    parser.add_argument('--signtool', type=Path)
    parser.add_argument('--verify-only', action='store_true')
    parser.add_argument('--print-signtool', action='store_true')
    args = parser.parse_args()
    signtool = find_signtool(args.signtool)
    if args.print_signtool:
        print(signtool)
    if not args.files:
        if args.print_signtool:
            return
        parser.error('At least one executable is required.')
    if args.verify_only:
        for path in args.files:
            verify_file(path, signtool)
        return
    if not args.certificate:
        parser.error('Set PHOTO_SIGNING_CERTIFICATE or pass --certificate.')
    password = os.environ.get(args.password_variable)
    if password is None:
        parser.error(f'Set the {args.password_variable} environment variable; an empty PFX password is allowed.')
    certificate = Path(args.certificate)
    for path in args.files:
        sign_file(path, signtool, certificate, password, args.timestamp_url)


if __name__ == '__main__':
    main()
