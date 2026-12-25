import hashlib
import json
import re
from pathlib import Path

PUBLIC_CONFIG = "lanqiao-public.json"
MANIFEST_KEY = "lanqiao"
INCLUDE_ORDER = 30

MOUNT = "/lanqiao/"
RUNTIME = "cloud-functions/lanqiao/api/"
FUNCTIONS = {RUNTIME + name for name in (
    "index.py", "app.py", "hosted_lanqiao.py", "bundled_content.py", "practice_records.py", "study_plan.py",
)}
STATIC = {"lanqiao/index.html", "lanqiao/fonts/study-sans.ttf"}
TUTOR = RUNTIME + "ai_tutor.py"
ASSET = re.compile(r"lanqiao/assets/index-[A-Za-z0-9_-]+\.(js|css)")
ROUTE_HEADERS = {
    "source": "/lanqiao/*",
    "headers": [
        {"key": "Cache-Control", "value": "private, no-store"},
        {"key": "X-Robots-Tag", "value": "noindex, nofollow"},
    ],
}
MIDDLEWARE = """export function middleware(context) {
  const url = new URL(context.request.url);
  if (url.pathname === '/lanqiao') {
    return new Response(null, {
      status: 308,
      headers: { Location: '/lanqiao/' + url.search, 'Cache-Control': 'no-store' }
    });
  }
  return context.next();
}

export const config = {
  matcher: '/lanqiao',
};
"""


def data(value):
    return value.read_bytes() if isinstance(value, Path) else value


def release_files(manifest):
    files = manifest["files"]
    if manifest["mount"] != MOUNT or not (STATIC | FUNCTIONS).issubset(files):
        raise ValueError("Incomplete Lanqiao release")
    assets = set(files) - STATIC - FUNCTIONS - {TUTOR}
    if len(assets) != 2 or {name.rsplit(".", 1)[-1] for name in assets} != {"js", "css"}:
        raise ValueError("Unexpected Lanqiao static files")
    if not all(ASSET.fullmatch(name) for name in assets):
        raise ValueError("Unsafe Lanqiao asset path")
    return files


def include(entries, config_path, previous=None):
    config_path = Path(config_path)
    if not config_path.exists():
        return entries, None
    config = json.loads(config_path.read_text(encoding="utf-8"))
    if set(config) != {"directory", "manifest"}:
        raise ValueError("Invalid Lanqiao release registration")
    directory = Path(config["directory"]).resolve(strict=True)
    manifest = json.loads(Path(config["manifest"]).read_text(encoding="utf-8"))
    files = release_files(manifest)
    actual = {path.relative_to(directory).as_posix() for path in directory.rglob("*") if path.is_file()}
    if set(files) != actual:
        raise ValueError("Lanqiao file list changed")

    merged = dict(entries)
    if previous is not None:
        previous_files = release_files(previous)
        previous_entries = {name for name in entries if name.startswith(("lanqiao/", RUNTIME))}
        if set(previous_files) != previous_entries:
            raise ValueError("Lanqiao baseline files do not match")
        for name, expected in previous_files.items():
            if hashlib.sha256(data(entries[name])).hexdigest() != expected:
                raise ValueError("Lanqiao baseline checksum mismatch: " + name)
            del merged[name]

    for name, expected in files.items():
        path = directory / name
        if name in merged or path.is_symlink() or not path.resolve().is_relative_to(directory):
            raise ValueError("Lanqiao file conflict: " + name)
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError("Lanqiao checksum mismatch: " + name)
        merged[name] = path

    edgeone = json.loads(data(merged["edgeone.json"]))
    route_headers = [rule for rule in edgeone["headers"] if rule["source"].startswith(MOUNT)]
    if previous is not None:
        if route_headers != [ROUTE_HEADERS]:
            raise ValueError("Lanqiao baseline route headers do not match")
    elif route_headers:
        raise ValueError("Lanqiao route headers already exist")
    else:
        edgeone["headers"].append(ROUTE_HEADERS)
    if TUTOR in files:
        edgeone.setdefault("cloudFunctions", {}).setdefault("python", {})["maxDuration"] = 120
    merged["edgeone.json"] = (json.dumps(edgeone, ensure_ascii=False, indent=2) + "\n").encode()
    if previous is not None:
        return merged, manifest

    worker = data(merged["sw.js"]).decode("utf-8")
    anchors = [
        ("const request=event.request,url=new URL(request.url);", "url"),
        ("const r=e.request,u=new URL(r.url);", "u"),
    ]
    matches = [(anchor, variable) for anchor, variable in anchors if worker.count(anchor) == 1]
    if len(matches) != 1 or "/lanqiao" in worker:
        raise ValueError("Review Lanqiao service worker isolation")
    anchor, variable = matches[0]
    guard = f"if({variable}.pathname==='/lanqiao'||{variable}.pathname.startsWith('/lanqiao/'))return;"
    merged["sw.js"] = worker.replace(anchor, anchor + guard).encode()

    if "middleware.js" in merged:
        middleware = data(merged["middleware.js"]).decode("utf-8")
        check = "if (url.pathname !== '/midnight-store') return context.next();"
        redirect = "Location: '/midnight-store/' + url.search"
        matcher = "matcher: '/midnight-store'"
        if not all(middleware.count(value) == 1 for value in (check, redirect, matcher)):
            raise ValueError("Review Lanqiao redirect against the existing middleware")
        middleware = middleware.replace(check, "if (!['/midnight-store', '/lanqiao'].includes(url.pathname)) return context.next();")
        middleware = middleware.replace(redirect, "Location: url.pathname + '/' + url.search")
        middleware = middleware.replace(
            "export const config = { " + matcher + " };",
            "export const config = {\n  matcher: ['/midnight-store', '/lanqiao'],\n};",
        )
    else:
        middleware = MIDDLEWARE
    merged["middleware.js"] = middleware.encode()
    return merged, manifest
