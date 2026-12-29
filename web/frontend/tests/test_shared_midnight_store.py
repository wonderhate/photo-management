import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    'shared_midnight', Path(__file__).resolve().parents[1] / 'scripts/shared-midnight-store.py')
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)


class SharedMidnightTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.app = self.root / 'public'
        self.registry = self.root / 'registry.json'
        self.manifest = self.root / 'manifest.json'
        self.entries = {
            'index.html': b'<main>Photos</main>',
            'cosmic-atlas/index.html': b'<main>Atlas</main>',
            'edgeone.json': b'{"headers":[{"source":"/cosmic-atlas/*","headers":[]}]}',
            'sw.js': b"self.addEventListener('fetch',e=>{const r=e.request,u=new URL(r.url);if(u.pathname.startsWith('/cosmic-atlas/'))return;e.respondWith(fetch(r));});",
        }
        files = {}
        for name in shared.REQUIRED:
            file = self.app / name
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(b'synthetic fixture')
            files[name] = hashlib.sha256(file.read_bytes()).hexdigest()
        self.manifest.write_text(json.dumps({'mount': '/midnight-store/', 'files': files}))
        self.registry.write_text(json.dumps({'directory': str(self.app), 'manifest': str(self.manifest)}))

    def tearDown(self):
        self.temp.cleanup()

    def test_preserves_existing_apps_and_isolates_pwa(self):
        result, metadata = shared.include(self.entries, self.registry)
        for name in ('index.html', 'cosmic-atlas/index.html'):
            self.assertEqual(result[name], self.entries[name])
        self.assertEqual(len(metadata['files']), len(shared.REQUIRED))
        self.assertIn(b"u.pathname.startsWith('/midnight-store/')", result['sw.js'])
        self.assertIn(b"u.pathname.startsWith('/cosmic-atlas/')", result['sw.js'])
        rules = json.loads(result['edgeone.json'])
        self.assertEqual(rules['headers'][0]['source'], '/cosmic-atlas/*')
        self.assertIn('middleware.js', result)
        self.assertEqual(json.loads(result['package.json'])['type'], 'module')

    def test_missing_registration_preserves_release(self):
        result, metadata = shared.include(self.entries, self.root / 'absent.json')
        self.assertEqual(result, self.entries)
        self.assertIsNone(metadata)

    def test_rejects_tampered_files_and_unregistered_secrets(self):
        file = self.app / 'midnight-store/index.html'
        original = file.read_bytes()
        file.write_bytes(b'tampered')
        with self.assertRaisesRegex(ValueError, 'verification failed'):
            shared.include(self.entries, self.registry)
        file.write_bytes(original)
        (self.app / '.env').write_text('synthetic secret')
        with self.assertRaisesRegex(ValueError, 'file list changed'):
            shared.include(self.entries, self.registry)

    def test_rejects_collisions_and_unreviewed_worker(self):
        with self.assertRaisesRegex(ValueError, 'collides'):
            shared.include({**self.entries, 'midnight-store/index.html': b'existing'}, self.registry)
        with self.assertRaisesRegex(ValueError, 'service worker changed'):
            shared.include({**self.entries, 'sw.js': b'unreviewed'}, self.registry)


if __name__ == '__main__':
    unittest.main()
