import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    'shared_atlas', Path(__file__).resolve().parents[1] / 'scripts/shared-cosmic-atlas.py')
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)


class SharedAtlasTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.app = self.root / 'public'
        self.files = {
            'index.html': b'<main>Atlas</main>',
            'models/hand_landmarker.task': b'synthetic model',
            'vision/hand-worker.js': b'synthetic worker',
            'vision/vision_bundle.mjs': b'synthetic module',
            'vision/vision_wasm_internal.wasm': b'synthetic wasm',
        }
        self.registry = self.root / 'registry.json'
        self.manifest = self.root / 'manifest.json'
        self.entries = {
            'index.html': b'<main>Photos</main>',
            'edgeone.json': json.dumps({'headers': [{
                'source': '/*', 'headers': [
                    {'key': 'Permissions-Policy', 'value': 'camera=(), microphone=()'}
                ]}]}).encode(),
            'sw.js': b"self.addEventListener('fetch',e=>{const r=e.request,u=new URL(r.url);e.respondWith(fetch(r));});",
        }
        self.register()

    def tearDown(self):
        self.temp.cleanup()

    def register(self):
        for name, value in self.files.items():
            path = self.app / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(value)
        self.manifest.write_text(json.dumps({
            'mount': '/cosmic-atlas/',
            'files': {name: hashlib.sha256(value).hexdigest() for name, value in self.files.items()},
        }))
        self.registry.write_text(json.dumps({'directory': str(self.app), 'manifest': str(self.manifest)}))

    def test_no_registration_keeps_existing_release(self):
        result, meta = shared.include(self.entries, self.root / 'absent.json')
        self.assertEqual(result, self.entries)
        self.assertIsNone(meta)

    def test_preserves_photo_bytes_and_scopes_camera_and_wasm_permissions(self):
        result, meta = shared.include(self.entries, self.registry)
        self.assertEqual(result['index.html'], self.entries['index.html'])
        self.assertEqual(len(meta['files']), len(self.files))
        rules = json.loads(result['edgeone.json'])['headers']
        self.assertEqual(rules[0]['headers'][0]['value'], 'camera=(), microphone=()')
        scoped = rules[1]
        self.assertEqual(scoped['source'], '/cosmic-atlas/*')
        self.assertIn('camera=(self)', scoped['headers'][0]['value'])
        self.assertIn("'wasm-unsafe-eval'", scoped['headers'][1]['value'])
        self.assertEqual(rules[-1]['source'], '/cosmic-atlas/vision/*.mjs')
        self.assertEqual(rules[-1]['headers'][0]['value'], 'text/javascript; charset=utf-8')
        self.assertIn(b"u.pathname.startsWith('/cosmic-atlas/')", result['sw.js'])

    def test_rejects_tampered_missing_and_extra_files(self):
        file = self.app / 'index.html'
        file.write_bytes(b'tampered')
        with self.assertRaisesRegex(ValueError, 'verification failed'):
            shared.include(self.entries, self.registry)
        file.unlink()
        with self.assertRaisesRegex(ValueError, 'file list changed'):
            shared.include(self.entries, self.registry)
        self.register()
        (self.app / 'private.key').write_text('synthetic secret')
        with self.assertRaisesRegex(ValueError, 'file list changed'):
            shared.include(self.entries, self.registry)

    def test_rejects_private_file_even_if_registered(self):
        self.files['assets/session.dpapi'] = b'synthetic secret'
        self.register()
        with self.assertRaisesRegex(ValueError, 'Unexpected'):
            shared.include(self.entries, self.registry)

    def test_rejects_collisions_and_unknown_service_worker(self):
        with self.assertRaisesRegex(ValueError, 'collides'):
            shared.include({**self.entries, 'cosmic-atlas/index.html': b'existing'}, self.registry)
        with self.assertRaisesRegex(ValueError, 'service worker changed'):
            shared.include({**self.entries, 'sw.js': b'new implementation'}, self.registry)


if __name__ == '__main__':
    unittest.main()
