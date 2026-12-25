import hashlib
import json
import re
from pathlib import Path

PUBLIC_CONFIG = 'birthday-surprise-public.json'
MANIFEST_KEY = 'birthday'
INCLUDE_ORDER = 40

MOUNT = '/birthday-surprise/'
STATIC_PREFIX = MOUNT.lstrip('/')
RUNTIME = 'cloud-functions/birthday-surprise/'
FUNCTIONS = {
    'cloud-functions/birthday-surprise/api/[[route]].js',
    'cloud-functions/birthday-surprise/runtime/accounts.mjs',
    'cloud-functions/birthday-surprise/runtime/database.mjs',
}
STATIC = {
    'birthday-surprise/index.html', 'birthday-surprise/app.js', 'birthday-surprise/auth-ui.js',
    'birthday-surprise/particles.js', 'birthday-surprise/hands.js', 'birthday-surprise/gesture-guide.js',
    'birthday-surprise/styles.css',
}
ADMIN = {STATIC_PREFIX + 'admin/' + name for name in ('index.html', 'style.css', 'admin.js')}
CSP = ("default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; worker-src 'self' blob:; "
       "style-src 'self' 'unsafe-inline'; img-src 'self' blob: data:; media-src 'self' blob:; "
       "font-src 'self'; connect-src 'self' blob:; object-src 'none'; frame-src 'none'; "
       "base-uri 'self'; frame-ancestors 'none'; form-action 'self'")


def data(value):
    return value.read_bytes() if isinstance(value, Path) else value


def release_files(manifest):
    files = manifest.get('files', {})
    required = STATIC | FUNCTIONS | ADMIN
    if manifest.get('mount') != MOUNT or not required.issubset(files):
        raise ValueError('Incomplete Birthday release')
    allowed = re.compile(r'birthday-surprise/(?:assets/[a-z-]+\.webp|vendor/mediapipe/(?:LICENSE\.txt|README\.md|hand_landmarker\.task|vision_bundle\.js|wasm/[a-z_]+\.(?:js|wasm)))')
    if any(name not in required and not allowed.fullmatch(name) for name in files):
        raise ValueError('Unexpected Birthday release file')
    if not all(re.fullmatch(r'[a-f0-9]{64}', digest) for digest in files.values()):
        raise ValueError('Invalid Birthday release checksum')
    return files


def include(entries, config_path, previous=None):
    config_path = Path(config_path)
    if not config_path.exists():
        return entries, None
    config = json.loads(config_path.read_text(encoding='utf-8'))
    if set(config) != {'directory', 'manifest'}:
        raise ValueError('Invalid Birthday registration')
    directory = Path(config['directory']).resolve(strict=True)
    manifest = json.loads(Path(config['manifest']).read_text(encoding='utf-8'))
    files = release_files(manifest)
    actual = {path.relative_to(directory).as_posix() for path in directory.rglob('*') if path.is_file()}
    if actual != set(files):
        raise ValueError('Birthday file list changed')
    merged = dict(entries)
    if previous is not None:
        old = release_files(previous)
        existing = {name for name in merged if name.startswith((STATIC_PREFIX, RUNTIME))}
        if set(old) != existing:
            raise ValueError('Birthday baseline files do not match')
        for name, expected in old.items():
            if hashlib.sha256(data(merged[name])).hexdigest() != expected:
                raise ValueError('Birthday baseline checksum mismatch: ' + name)
            del merged[name]
    for name, expected in files.items():
        path = directory / name
        if name in merged or path.is_symlink() or not path.resolve().is_relative_to(directory):
            raise ValueError('Birthday path conflict: ' + name)
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError('Birthday checksum mismatch: ' + name)
        merged[name] = path
    package = json.loads(data(merged.get('package.json', b'{"private":true,"type":"module"}')))
    if package.get('type') != 'module':
        raise ValueError('Birthday functions require ES modules')
    merged.setdefault('package.json', (json.dumps(package) + '\n').encode())
    edgeone = json.loads(data(merged['edgeone.json']))
    rules = [rule for rule in edgeone['headers'] if rule['source'].startswith(MOUNT)]
    if previous is None and rules:
        raise ValueError('Birthday headers already exist')
    if previous is not None and len(rules) != 3:
        raise ValueError('Birthday baseline headers changed')
    if previous is None:
        edgeone['headers'].append({
            'source': MOUNT + '*',
            'headers': [
                {'key': 'Cache-Control', 'value': 'private, no-store'},
                {'key': 'X-Robots-Tag', 'value': 'noindex, nofollow'},
                {'key': 'Permissions-Policy', 'value': 'camera=(self), microphone=(), geolocation=()'},
                {'key': 'Content-Security-Policy', 'value': CSP},
            ],
        })
        for suffix, content_type in [('wasm/*.wasm', 'application/wasm'), ('wasm/*.js', 'text/javascript')]:
            edgeone['headers'].append({
                'source': MOUNT + 'vendor/mediapipe/' + suffix,
                'headers': [{'key': 'Content-Type', 'value': content_type}],
            })
    merged['edgeone.json'] = (json.dumps(edgeone, ensure_ascii=False, indent=2) + '\n').encode()
    if previous is not None:
        return merged, manifest
    worker = data(merged['sw.js']).decode('utf-8')
    anchors = [('const request=event.request,url=new URL(request.url);', 'url'),
               ('const r=e.request,u=new URL(r.url);', 'u')]
    matches = [(anchor, variable) for anchor, variable in anchors if worker.count(anchor) == 1]
    if len(matches) != 1 or '/birthday-surprise' in worker:
        raise ValueError('Review Birthday service worker isolation')
    anchor, variable = matches[0]
    guard = f"if({variable}.pathname==='/birthday-surprise'||{variable}.pathname.startsWith('/birthday-surprise/'))return;"
    merged['sw.js'] = worker.replace(anchor, anchor + guard).encode()
    middleware = data(merged.get('middleware.js', b'')).decode('utf-8')
    birthday_redirects = "'/birthday-surprise', '/birthday-surprise/admin'"
    if middleware:
        old_check = "if (!['/midnight-store', '/lanqiao'].includes(url.pathname)) return context.next();"
        old_matcher = "matcher: ['/midnight-store', '/lanqiao'],"
        if middleware.count(old_check) != 1 or middleware.count(old_matcher) != 1:
            raise ValueError('Review Birthday shared redirect')
        paths = "'/midnight-store', '/lanqiao', " + birthday_redirects
        middleware = middleware.replace(old_check, f"if (![{paths}].includes(url.pathname)) return context.next();")
        middleware = middleware.replace(old_matcher, f"matcher: [{paths}],")
    else:
        middleware = """export function middleware(context) {
  const url = new URL(context.request.url);
  if (![PATHS].includes(url.pathname)) return context.next();
  return new Response(null, {
    status: 308,
    headers: { Location: url.pathname + '/' + url.search, 'Cache-Control': 'no-store' }
  });
}
export const config = { matcher: [PATHS] };
""".replace('PATHS', birthday_redirects)
    merged['middleware.js'] = middleware.encode()
    return merged, manifest
