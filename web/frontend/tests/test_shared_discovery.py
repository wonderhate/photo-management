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

    def test_include_order_overrides_filename_order(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name, key, order in [('z', 'last_key', 10), ('a', 'first_key', 20)]:
                (root / f'shared-{name}.py').write_text(f"""
PUBLIC_CONFIG = '{name}-site.json'
MANIFEST_KEY = '{key}'
INCLUDE_ORDER = {order}


def include(entries, config_path):
    return {{**entries, '{name}': config_path}}, {{'count': len(entries)}}
""", encoding='utf-8')
            entries, info = showcase.include_shared({}, root, root / 'configs')
            self.assertEqual(list(info), ['last_key', 'first_key'])
            self.assertEqual(info, {'last_key': {'count': 0}, 'first_key': {'count': 1}})

    def test_registered_modules_declare_their_packaging_contract(self):
        # A wrong PUBLIC_CONFIG or MANIFEST_KEY silently drops a whole shared site
        # from the release, and a wrong INCLUDE_ORDER changes the middleware order.
        expected = {
            'shared-cosmic-atlas.py': ('cosmic-atlas-public.json', 'cosmic_atlas', 10),
            'shared-midnight-store.py': ('midnight-store-public.json', 'midnight_store', 20),
            'shared-lanqiao.py': ('lanqiao-public.json', 'lanqiao', 30),
            'shared-birthday.py': ('birthday-surprise-public.json', 'birthday', 40),
        }
        found = {}
        for path in sorted(scripts.glob('shared-*.py')):
            spec = importlib.util.spec_from_file_location(path.stem.replace('-', '_'), path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            found[path.name] = (module.PUBLIC_CONFIG, module.MANIFEST_KEY, module.INCLUDE_ORDER)
        self.assertEqual(found, expected)


if __name__ == '__main__':
    unittest.main()
