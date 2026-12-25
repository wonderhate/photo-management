import contextlib
import copy
import io
import json
import unittest
from pathlib import Path

from scripts.validate_manifests import backup, capability, main

ROOT = Path(__file__).resolve().parents[1]


class ManifestTests(unittest.TestCase):
    def load(self, relative: str) -> dict:
        return json.loads((ROOT / relative).read_text(encoding='utf-8'))

    def invoke(self, relative: str, kind: str) -> tuple[int, str]:
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors):
            result = main([str(ROOT / relative), '--kind', kind])
        return result, errors.getvalue()

    def test_all_valid_examples_pass(self) -> None:
        for name in ('desktop', 'browser', 'showcase'):
            with self.subTest(capability=name):
                self.assertEqual(self.invoke(f'examples/capability-{name}.json', 'capability')[0], 0)
        for name in ('desktop', 'browser'):
            with self.subTest(backup=name):
                self.assertEqual(self.invoke(f'examples/backup-{name}.json', 'backup')[0], 0)

    def test_negative_fixtures_hit_their_named_validation_branch(self) -> None:
        cases = {
            'capability-unknown-status.json': ('capability', 'unknown status'),
            'capability-missing-alternative.json': ('capability', 'in_browser_alternative'),
            'capability-unknown-version.json': ('capability', 'version must be 1'),
            'capability-missing-field.json': ('capability', 'offlineMaps'),
            'backup-missing-common-field.json': ('backup', 'created_at'),
            'backup-dpapi-included.json': ('backup', 'dpapi_excluded'),
            'backup-unknown-state.json': ('backup', 'external_originals_policy'),
        }
        for name, (kind, message) in cases.items():
            with self.subTest(fixture=name):
                result, errors = self.invoke(f'scripts/manifest-fixtures/{name}', kind)
                self.assertEqual(result, 1)
                self.assertIn(message, errors)

    def test_unavailable_capability_messages_do_not_claim_support(self) -> None:
        for runtime in ('browser', 'showcase'):
            value = self.load(f'examples/capability-{runtime}.json')
            for name, feature in value['features'].items():
                if feature['status'] != 'unavailable':
                    continue
                with self.subTest(runtime=runtime, feature=name):
                    self.assertNotIn('支持', feature['message']['zh'])
                    self.assertNotIn('available', feature['message']['en'].lower())

    def test_validator_rejects_support_claim_for_unavailable_capability(self) -> None:
        value = copy.deepcopy(self.load('examples/capability-browser.json'))
        value['features']['smartAlbums']['message']['zh'] = '支持智能影集。'
        with self.assertRaisesRegex(ValueError, 'unavailable message'):
            capability(value)

    def test_backup_requires_complete_dynamic_directory_classification(self) -> None:
        for runtime, category, missing in (
            ('desktop', 'required', 'exports'),
            ('desktop', 'rebuildable', 'thumbnails'),
            ('desktop', 'excluded', 'recycle'),
            ('desktop', 'external', 'originals'),
            ('browser', 'required', 'library.json'),
            ('browser', 'external', 'directory-handles'),
        ):
            with self.subTest(runtime=runtime, category=category, missing=missing):
                value = copy.deepcopy(self.load(f'examples/backup-{runtime}.json'))
                self.assertIn('directory_contract', value)
                value['directory_contract'][category].remove(missing)
                with self.assertRaisesRegex(ValueError, category):
                    backup(value)


if __name__ == '__main__':
    unittest.main()
