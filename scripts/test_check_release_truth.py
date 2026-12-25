import json
import unittest

try:
    from scripts.check_release_truth import validate_release_metadata, render_asset_checklist
except ModuleNotFoundError:
    from check_release_truth import validate_release_metadata, render_asset_checklist


class ReleaseTruthTests(unittest.TestCase):
    def setUp(self) -> None:
        self.metadata = {
            "version": "2.7.4",
            "displayVersion": "2.7.4",
            "baseUrl": "https://ai.photomanagement.online/downloads/2.7.4/",
            "fallbackBaseUrl": "https://github.com/wonderhate/photo-management/releases/download/v2.7.4/",
            "releaseUrl": "https://github.com/wonderhate/photo-management/releases/tag/v2.7.4",
            "files": [{"kind":"installer","name": "PhotoCollection-Setup-2.7.4-x64.exe", "bytes": 10, "sha256": "a" * 64},{"kind":"zip","name":"PhotoCollection-Windows-2.7.4.zip","bytes":20,"sha256":"b" * 64}],
        }

    def test_valid_release_metadata(self) -> None:
        self.assertEqual(validate_release_metadata(self.metadata, "2.7.4"), [])

    def test_version_conflict_is_reported(self) -> None:
        broken = json.loads(json.dumps(self.metadata))
        broken["displayVersion"] = "2.7.3"
        issues = validate_release_metadata(broken, "2.7.4")
        self.assertTrue(any("displayVersion" in issue for issue in issues))

    def test_asset_checklist_is_local_only(self) -> None:
        checklist = render_asset_checklist("2.7.4", self.metadata)
        self.assertIn("PhotoCollection-Setup-2.7.4-x64.exe", checklist)
        self.assertIn("完整 SHA-256", checklist)


if __name__ == "__main__":
    unittest.main()

