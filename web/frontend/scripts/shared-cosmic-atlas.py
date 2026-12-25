"""Include the owner's hash-pinned Cosmic Atlas in ordinary photo releases."""
import hashlib
import json
import re
from pathlib import Path, PurePosixPath

PUBLIC_CONFIG = 'cosmic-atlas-public.json'
MANIFEST_KEY = 'cosmic_atlas'
INCLUDE_ORDER = 10

PREFIX = 'cosmic-atlas/'
CSP = ("default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; "
       "worker-src 'self' blob:; style-src 'self' 'unsafe-inline'; "
       "img-src 'self' blob: data:; media-src 'self' blob:; font-src 'self'; "
       "connect-src 'self' blob:; object-src 'none'; frame-src 'none'; "
       "base-uri 'self'; frame-ancestors 'none'; form-action 'none'")


def data(value):
    return value.read_bytes() if isinstance(value, Path) else value


def include(entries, config_path):
    """No registry means unchanged releases; broken registrations fail closed."""
    config_path = Path(config_path)
    if not config_path.exists():
        return entries, None
    config = json.loads(config_path.read_text(encoding='utf-8'))
    if set(config) != {'directory', 'manifest'}:
        raise ValueError('Invalid Cosmic Atlas registration.')
    directory = Path(config['directory']).resolve(strict=True)
    manifest = json.loads(Path(config['manifest']).read_text(encoding='utf-8'))
    files = manifest.get('files', {})
    required = {'index.html', 'models/hand_landmarker.task', 'vision/hand-worker.js',
                'vision/vision_bundle.mjs', 'vision/vision_wasm_internal.wasm'}
    if manifest.get('mount') != '/cosmic-atlas/' or not required.issubset(files):
        raise ValueError('Incomplete Cosmic Atlas public manifest.')
    actual = {p.relative_to(directory).as_posix() for p in directory.rglob('*') if p.is_file()}
    if actual != set(files):
        raise ValueError('Cosmic Atlas public file list changed; prepare it again.')
    merged = dict(entries)
    for name, expected in files.items():
        relative = PurePosixPath(name)
        if (relative.is_absolute() or '..' in relative.parts or '\\' in name
                or any(part.startswith('.') for part in relative.parts)
                or (len(relative.parts) == 1 and name not in {'index.html', 'atlas.svg', 'boot-fallback.js'})
                or (len(relative.parts) > 1 and relative.parts[0] not in
                    {'assets', 'fonts', 'models', 'textures', 'vision'})
                or relative.suffix not in {'.html', '.svg', '.js', '.mjs', '.css', '.wasm',
                                           '.task', '.woff2', '.txt', '.json', '.jpg', '.png', '.webp'}
                or not re.fullmatch('[a-f0-9]{64}', expected)):
            raise ValueError('Unexpected Cosmic Atlas public artifact: ' + name)
        file = directory / name
        if (file.is_symlink() or not file.resolve().is_relative_to(directory)
                or file.stat().st_size > 25 * 1024 * 1024
                or hashlib.sha256(file.read_bytes()).hexdigest() != expected):
            raise ValueError('Cosmic Atlas file verification failed: ' + name)
        if PREFIX + name in merged:
            raise ValueError('Cosmic Atlas path collides with the photo website.')
        merged[PREFIX + name] = file
    # Specific rules follow the existing global rules; photo permissions stay intact.
    edgeone = json.loads(data(merged['edgeone.json']))
    edgeone.setdefault('headers', []).append({
        'source': '/cosmic-atlas/*',
        'headers': [
            {'key': 'Permissions-Policy', 'value': 'camera=(self), microphone=(), geolocation=()'},
            {'key': 'Content-Security-Policy', 'value': CSP},
        ],
    })
    edgeone['headers'].append({
        'source': '/cosmic-atlas/vision/*.wasm',
        'headers': [{'key': 'Content-Type', 'value': 'application/wasm'}],
    })
    # EdgeOne otherwise serves .mjs as application/octet-stream; module imports fail.
    edgeone['headers'].append({
        'source': '/cosmic-atlas/vision/*.mjs',
        'headers': [{'key': 'Content-Type', 'value': 'text/javascript; charset=utf-8'}],
    })
    edgeone.setdefault('redirects', []).append({
        'source': '/cosmic-atlas', 'destination': '/cosmic-atlas/', 'statusCode': 308,
    })
    merged['edgeone.json'] = (json.dumps(edgeone, ensure_ascii=False, indent=2) + '\n').encode()
    # The photography PWA must not cache Atlas models/textures or intercept its requests.
    worker = data(merged['sw.js']).decode('utf-8')
    markers = [
        ("const request=event.request,url=new URL(request.url);",
         "if(url.pathname==='/cosmic-atlas'||url.pathname.startsWith('/cosmic-atlas/'))return;"),
        ("const r=e.request,u=new URL(r.url);",
         "if(u.pathname==='/cosmic-atlas'||u.pathname.startsWith('/cosmic-atlas/'))return;"),
    ]
    matches = [(marker, guard) for marker, guard in markers if worker.count(marker) == 1]
    if len(matches) != 1:
        raise ValueError('Photo service worker changed; review the shared-site exclusion.')
    marker, guard = matches[0]
    merged['sw.js'] = worker.replace(marker, marker + guard).encode()
    return merged, {'mount': '/cosmic-atlas/', 'files': files}
