"""Acceptance for pinned public releases, on disposable GitHub Windows runners."""
import argparse
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
TARGET = "2.7.5"
DIGESTS = {
    "2.7.5": "72348e9759b7fb7057db4bb9cfa2ac45c7d2876d945dc6a9aaf790bf934c4671",
    "2.6.1": "ba0b0b8a7e35b6f3cb4ee4c4c6949de2fd5ea92d50d21d728780d4d2114de2be",
    "2.7.3": "2a98b01aa7069481e8d92cec445dd92cfef5d995975ac6bafbe89bade5160891",
    "2.7.4": "829b2d7a0ad2d1446df4814f7f135ac3eb3f40af7ea33cf47713aa3775dd09f5",
}


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def require(condition, message):
    if not condition:
        raise RuntimeError(str(message))


def installer(version, folder):
    name = f"PhotoCollection-Setup-{version}-x64.exe"
    path = folder / name
    if not path.exists():
        url = f"https://github.com/wonderhate/photo-management/releases/download/v{version}/{name}"
        urllib.request.urlretrieve(url, path)
    actual = digest(path)
    require(actual == DIGESTS[version], (name, actual))
    print(name, actual, flush=True)
    return path


def registrations():
    import winreg
    from verify_installer import KEY

    entries = []
    for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        # Read physical paths in the native view, counting shared keys only once.
        for key in (KEY, KEY.replace("Software", r"Software\WOW6432Node", 1)):
            try:
                reg = winreg.OpenKey(hive, key, access=winreg.KEY_READ | winreg.KEY_WOW64_64KEY)
            except FileNotFoundError:
                continue
            with reg:
                entries.append(tuple(winreg.QueryValueEx(reg, field)[0]
                                     for field in ("InstallLocation", "DisplayVersion")))
    return entries


def snapshot(path):
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        require(db.execute("PRAGMA integrity_check").fetchall() == [("ok",)], path)
        version = db.execute("PRAGMA user_version").fetchone()[0]
        photos = db.execute("SELECT id,file_path,file_hash FROM photos ORDER BY id").fetchall()
        drafts = db.execute("SELECT id,photo_id,name,export_path FROM watermark_drafts ORDER BY id").fetchall()
        return version, (photos, drafts)


def populate(exe, env, work, logs, original):
    status = logs / "seed.json"
    process = subprocess.Popen([exe, "--serve", "--duration", "60", "--status-file", status], env=env)
    try:
        for _ in range(600):
            if status.is_file() and status.stat().st_size:
                break
            require(process.poll() is None, "Fixture server stopped during startup")
            time.sleep(.2)
        url = json.loads(status.read_text())["url"]
        require(url.startswith("http://127.0.0.1:"), url)
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

        def api(path, body=None):
            request = urllib.request.Request(url + path, data=None if body is None else json.dumps(body).encode(),
                                             headers={"Content-Type": "application/json"})
            with opener.open(request, timeout=30) as response:
                return json.load(response)

        job = api("/api/photos/import", {"paths": [str(original)]})
        for _ in range(150):
            result = api("/api/jobs/" + job["id"])
            if result["status"] in ("failed", "completed"):
                break
            time.sleep(.2)
        require(result["status"] == "completed" and result["success"] == 1, result)
        photo, = api("/api/photos")["photos"]
        draft = api("/api/watermark/drafts", {"photo_id": photo["id"], "settings_json": {"template": "frame"}})
        api("/api/watermark/drafts/" + draft["id"] + "/export", {})
        exported, = (work / "exports").glob("*.jpg")
        require(process.wait(timeout=100) == 0, "Fixture server failed to close")
        return exported
    finally:
        if process.poll() is None:
            process.kill()
            process.wait()


def accept(old, packages, work, logs, source_probe):
    from PIL import Image
    from verify_installer import registration

    require(registration() is None and not registrations(), "Existing registration, refusing to install")
    install = work / "application"
    exe = install / "PhotoCollection.exe"
    group = "Photo Collection " + work.name
    shortcuts = Path(os.environ["APPDATA"]) / "Microsoft/Windows/Start Menu/Programs" / group
    require(not shortcuts.exists(), shortcuts)
    data = work / "data"
    profile = work / "profile"
    config = profile / "PhotoCollection/library-config.json"
    config.parent.mkdir(parents=True)
    config.write_text(json.dumps({"data_dir": str(data), "exports_dir": str(work / "exports"),
                                 "scan_paths": []}), encoding="utf-8")
    config_bytes = config.read_bytes()
    env = {k: v for k, v in os.environ.items() if not k.startswith("PHOTO_")
           and k not in ("OPENAI_API_KEY", "DASHSCOPE_API_KEY")}
    env.update(LOCALAPPDATA=str(profile), PHOTO_AUTOLOAD_AI="0")
    quiet = ["/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/SP-"]

    def setup(version, phase):
        subprocess.run([packages[version], *quiet, "/DIR=" + str(install), "/GROUP=" + group,
                        "/LOG=" + str(logs / (phase + ".log"))], check=True, timeout=600)
        rows = registrations()
        require(len(rows) == 1 and Path(rows[0][0]) == install and rows[0][1] == version, rows)
        require(exe.is_file() and len(list(shortcuts.glob("*.lnk"))) == 2, phase)
        if version == "2.7.5" and os.environ.get("PORTABLE_EXE_SHA256"):
            require(digest(exe) == os.environ["PORTABLE_EXE_SHA256"], "Installed EXE differs from portable ZIP")

    window_failures = []

    def window(version, phase):
        status = logs / (phase + ".json")
        try:
            subprocess.run([exe, "--window-check", "--status-file", status], env=env, check=True, timeout=120)
        except (subprocess.TimeoutExpired, subprocess.CalledProcessError):
            if not status.is_file():
                raise
            # The frozen exe displays an error dialog on a capability failure.
            # Record it, then independently verify migration, backups and uninstall.
            window_failures.append(phase)
        health = json.loads(status.read_text(encoding="utf-8"))
        require(health["window_loaded"] and health["version"] == version and Path(health["data_dir"]) == data, health)

    def remove(phase):
        rows = registrations()
        require(len(rows) == 1 and Path(rows[0][0]) == install, rows)
        subprocess.run([install / "unins000.exe", *quiet, "/LOG=" + str(logs / (phase + ".log"))],
                       check=True, timeout=300)
        for _ in range(200):
            if not registrations() and not shortcuts.exists() and not install.exists():
                return
            time.sleep(.1)
        raise RuntimeError(f"Incomplete uninstall: {install}, {shortcuts}, {registrations()}")

    original = work / "original.jpg"
    Image.new("RGB", (640, 480), "orange").save(original)
    original_hash = digest(original)
    database = data / "library.db"
    try:
        setup(old, "install")
        window(old, "old-window")
        exported = populate(exe, env, work, logs, original)
        export_hash = digest(exported)
        schema, records = snapshot(database)
        require(len(records[0]) == len(records[1]) == 1 and records[1][0][1] == records[0][0][0]
                and Path(records[0][0][1]) == original, records)
        require(schema < 28 if old == "2.6.1" else schema == 28, schema)
        backups = set((data / "backups").glob("*.db"))

        def preserved(expected):
            require(snapshot(database) == (expected, records), "Library records or schema changed")
            require(config.read_bytes() == config_bytes and digest(original) == original_hash
                    and digest(exported) == export_hash, "Configuration, original or export changed")

        candidate_profile = work / "legacy-webview-copy"
        if source_probe:
            shutil.copytree(profile / "PhotoCollection/webview", candidate_profile)
        setup(TARGET, "overlay")
        preserved(schema)
        window(TARGET, "upgraded-window")
        preserved(28)
        new_backups = set((data / "backups").glob("*.db")) - backups
        if schema < 28:
            require(any(snapshot(p) == (schema, records) for p in new_backups), "Missing pre-migration backup")
        remove("uninstall")
        preserved(28)
        setup(TARGET, "reinstall")
        window(TARGET, "reinstalled-window")
        preserved(28)
        if source_probe:
            # Probe the source fix separately against the shipped backend and a
            # copy of the retained OLD profile, never a warmed target profile.
            candidate = subprocess.run([sys.executable, "-m", "desktop.test_desktop_url",
                exe, candidate_profile, logs / "source-window.json"], cwd=ROOT, env=env, timeout=150)
        remove("final-uninstall")
        preserved(28)
        (logs / "library-checks.json").write_text(json.dumps(dict(source=old, target=TARGET, old_schema=schema,
            original_sha256=original_hash, export_sha256=export_hash, backups=len(new_backups), records=records, failed_windows=window_failures)))
        if source_probe:
            require(candidate.returncode == 0, "Source window regression probe failed")
        require(not window_failures, window_failures)
    finally:
        runtime = profile / "PhotoCollection/logs"
        if runtime.is_dir():
            shutil.copytree(runtime, logs / "runtime")
        # A failing job retains its exact state until the disposable runner is reclaimed.


def main():
    parser = argparse.ArgumentParser()
    global TARGET
    parser.add_argument("source", choices=DIGESTS)
    parser.add_argument("--target", choices=["2.7.4", "2.7.5"], default=TARGET)
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--sha256")
    args = parser.parse_args()
    TARGET = args.target
    if not args.candidate and (TARGET not in DIGESTS or args.source not in DIGESTS):
        parser.error("Unreleased versions require a verified candidate")
    if bool(args.candidate) != bool(args.sha256):
        parser.error("--candidate and --sha256 must be supplied together")
    require(os.name == "nt" and os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted"
            and os.environ.get("GITHUB_ACTIONS") == "true", "Requires a disposable hosted Windows runner")
    root = ROOT / ".test-artifacts"
    root.mkdir(exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="released-", dir=root))
    logs = root / ("evidence-" + args.source)
    logs.mkdir()
    if args.candidate:
        path = args.candidate.resolve(strict=True)
        actual = digest(path)
        require(actual == args.sha256 and actual not in DIGESTS.values(), "Candidate hash mismatch or released binary")
        packages = {TARGET: path}
        if args.source != TARGET:
            packages[args.source] = installer(args.source, work)
        (logs / "candidate.json").write_text(json.dumps(dict(commit=os.environ["GITHUB_SHA"],
            sha256=actual, source_sha256=digest(packages[args.source]), filename=path.name)))
    else:
        packages = {v: installer(v, work) for v in dict.fromkeys((args.source, TARGET))}
    accept(args.source, packages, work, logs, source_probe=TARGET == "2.7.4" and args.source == "2.6.1" and not args.candidate)


if __name__ == "__main__":
    main()
