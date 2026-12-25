import importlib.util
import tempfile
import unittest
from pathlib import Path

scripts = Path(__file__).resolve().parents[1] / 'scripts'
spec = importlib.util.spec_from_file_location('showcase', scripts / 'package-showcase.py')
showcase = importlib.util.module_from_spec(spec)
spec.loader.exec_module(showcase)


class SharedDiscoveryTests(unittest.TestCase):
    def test_discovers_modules_in_filename_order_and_uses_their_registration(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name, key in [('z', 'first_key'), ('a', 'second_key')]:
                (root / f'shared-{name}.py').write_text(f"""
PUBLIC_CONFIG = '{name}-site.json'
MANIFEST_KEY = '{key}'


def include(entries, config_path):
    return {{**entries, '{name}': config_path}}, {{'count': len(entries)}}
""", encoding='utf-8')
            entries, info = showcase.include_shared({}, root, root / 'configs')
            self.assertEqual(list(info), ['second_key', 'first_key'])
            self.assertEqual(info, {'second_key': {'count': 0}, 'first_key': {'count': 1}})
            self.assertEqual(entries, {'a': root / 'configs/a-site.json', 'z': root / 'configs/z-site.json'})


if __name__ == '__main__':
    unittest.main()
