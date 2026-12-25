import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    'shared_lanqiao', Path(__file__).resolve().parents[1] / 'scripts/shared-lanqiao.py')
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)


class SharedLanqiaoTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.app = self.root / 'public'
        self.registry = self.root / 'lanqiao-public.json'
        self.entries = {
            'index.html': b'<main>Photos</main>',
            'edgeone.json': b'{"headers":[]}',
            'sw.js': b'const r=e.request,u=new URL(r.url);',
        }

    def register(self):
        names = shared.STATIC | shared.FUNCTIONS | {
            'lanqiao/assets/index-abc.js', 'lanqiao/assets/index-abc.css',
        }
        files = {}
        for name in names:
            path = self.app / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(name.encode())
            files[name] = hashlib.sha256(path.read_bytes()).hexdigest()
        manifest = self.root / 'manifest.json'
        info = {'mount': '/lanqiao/', 'files': files}
        manifest.write_text(json.dumps(info), encoding='utf-8')
        self.registry.write_text(json.dumps({'directory': str(self.app), 'manifest': str(manifest)}),
                                 encoding='utf-8')
        return info

    def test_missing_registration_preserves_release(self):
        result, info = shared.include(self.entries, self.registry)
        self.assertIs(result, self.entries)
        self.assertIsNone(info)

    def test_merges_registered_files_and_preserves_photos(self):
        expected = self.register()
        result, info = shared.include(self.entries, self.registry)
        self.assertEqual(info, expected)
        self.assertEqual(result['index.html'], self.entries['index.html'])
        for name in expected['files']:
            self.assertEqual(result[name], self.app / name)
        self.assertIn(b"u.pathname.startsWith('/lanqiao/')", result['sw.js'])
        self.assertIn(b"'/lanqiao'", result['middleware.js'])
        self.assertEqual(json.loads(result['edgeone.json'])['headers'][0]['source'], '/lanqiao/*')

    def test_rejects_invalid_registration(self):
        self.registry.write_text('{}', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'Invalid Lanqiao'):
            shared.include(self.entries, self.registry)

    def test_rejects_tampered_file(self):
        self.register()
        (self.app / 'lanqiao/index.html').write_bytes(b'tampered')
        with self.assertRaisesRegex(ValueError, 'checksum mismatch'):
            shared.include(self.entries, self.registry)


if __name__ == '__main__':
    unittest.main()
