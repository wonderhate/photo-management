import hashlib
import json
import re
from pathlib import Path, PurePosixPath

PUBLIC_CONFIG = 'midnight-store-public.json'
MANIFEST_KEY = 'midnight_store'
INCLUDE_ORDER = 20

STATIC = {
    'index.html', 'app.js', 'questions.js', 'style.css', 'favicon.svg',
    'assets/store.png', 'assets/store-playful.ttf', 'assets/store-serif.ttf',
    'assets/OFL.txt', 'assets/OFL-playful.txt',
    '6d7482efe2aa7519410415230e5dcd53.txt',
}
FUNCTIONS = {
    'middleware.js',
    'cloud-functions/midnight-store/api/[[route]].js',
    'cloud-functions/midnight-store/runtime/edgeone-handler.mjs',
    'cloud-functions/midnight-store/runtime/application.mjs',
    'cloud-functions/midnight-store/runtime/database.mjs',
    'cloud-functions/midnight-store/runtime/cloudbase-database.mjs',
    'cloud-functions/midnight-store/runtime/public/questions.js',
}
PUBLIC = {'midnight-store/' + name for name in STATIC}
REQUIRED = PUBLIC | FUNCTIONS
CSP = ("default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
       "img-src 'self' data: blob:; font-src 'self'; connect-src 'self'; "
       "object-src 'none'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'")


def data(value):
    return value.read_bytes() if isinstance(value, Path) else value


def include(entries, config_path):
    config_path = Path(config_path)
    if not config_path.exists():
        return entries, None
    config = json.loads(config_path.read_text(encoding='utf-8'))
    if set(config) != {'directory', 'manifest'}:
        raise ValueError('Invalid Midnight Store registration.')
    directory = Path(config['directory']).resolve(strict=True)
    manifest = json.loads(Path(config['manifest']).read_text(encoding='utf-8'))
    files = manifest.get('files', {})
    if manifest.get('mount') != '/midnight-store/' or set(files) != REQUIRED:
        raise ValueError('Incomplete Midnight Store manifest or unexpected private files.')
    actual = {path.relative_to(directory).as_posix()
              for path in directory.rglob('*') if path.is_file()}
    if actual != REQUIRED:
        raise ValueError('Midnight Store file list changed; prepare the release again.')
    merged = dict(entries)
    for name, expected in files.items():
        relative = PurePosixPath(name)
        file = directory / name
        if (relative.is_absolute() or '..' in relative.parts or '\\' in name
                or not re.fullmatch('[a-f0-9]{64}', expected)
                or file.is_symlink() or not file.resolve().is_relative_to(directory)
                or file.stat().st_size > 25 * 1024 * 1024
                or hashlib.sha256(file.read_bytes()).hexdigest() != expected):
            raise ValueError('Midnight Store verification failed: ' + name)
        if name in merged:
            raise ValueError('Midnight Store path collides with the existing website.')
        merged[name] = file
    package = json.loads(data(merged.get('package.json', b'{"private":true,"type":"module"}')))
    if package.get('type') != 'module':
        raise ValueError('Shared function package must use ES modules.')
    merged.setdefault('package.json', (json.dumps(package) + '\n').encode())
    edgeone = json.loads(data(merged['edgeone.json']))
    edgeone.setdefault('headers', []).append({
        'source': '/midnight-store/*',
        'headers': [
            {'key': 'Content-Security-Policy', 'value': CSP},
            {'key': 'Permissions-Policy', 'value': 'camera=(), microphone=(), geolocation=()'},
            {'key': 'Cache-Control', 'value': 'no-store'},
        ],
    })
    merged['edgeone.json'] = (json.dumps(edgeone, ensure_ascii=False, indent=2) + '\n').encode()
    worker = data(merged['sw.js']).decode('utf-8')
    markers = [
        ("const request=event.request,url=new URL(request.url);", 'url'),
        ("const r=e.request,u=new URL(r.url);", 'u'),
    ]
    matches = [(marker, variable) for marker, variable in markers if worker.count(marker) == 1]
    if len(matches) != 1:
        raise ValueError('Photo service worker changed; review Midnight Store isolation.')
    marker, variable = matches[0]
    guard = f"if({variable}.pathname==='/midnight-store'||{variable}.pathname.startsWith('/midnight-store/'))return;"
    if guard in worker:
        raise ValueError('Midnight Store service worker exclusion already exists.')
    merged['sw.js'] = worker.replace(marker, marker + guard).encode()
    return merged, {'mount': '/midnight-store/', 'files': files}
