import json
import tempfile
import unittest
from pathlib import Path

try:
    from scripts.check_release_truth import (
        render_asset_checklist,
        validate_release_metadata,
        validate_repository,
    )
except ModuleNotFoundError:
    from check_release_truth import (
        render_asset_checklist,
        validate_release_metadata,
        validate_repository,
    )

ROOT = Path(__file__).resolve().parents[1]


def make_repo(base: Path, readme_version: str = "2.7.4") -> Path:
    """Minimal repository whose only release-truth variable is the root README version."""
    root = base / "repo"
    for relative in ("backend", "frontend", "web/frontend/src/browser", "docs"):
        (root / relative).mkdir(parents=True, exist_ok=True)
    (root / "backend/version.py").write_text('VERSION = "2.7.4"\n', encoding="utf-8")
    for relative in ("package.json", "frontend/package.json", "web/package.json", "web/frontend/package.json"):
        (root / relative).write_text(json.dumps({"version": "2.7.4"}), encoding="utf-8")
    for relative in ("package-lock.json", "frontend/package-lock.json", "web/frontend/package-lock.json"):
        (root / relative).write_text(
            json.dumps({"version": "2.7.4", "packages": {"": {"version": "2.7.4"}}}),
            encoding="utf-8",
        )
    # Public downloads: installer plus the unversioned checksum list, under a trial tag.
    (root / "README.md").write_text(
        f"当前版本 **{readme_version}**\n\n"
        "| [PhotoCollection-Setup-2.7.4-x64.exe](https://github.com/wonderhate/photo-management/releases/download/v2.7.4-trial.1/PhotoCollection-Setup-2.7.4-x64.exe) | 试用安装包 |\n"
        "| [SHA256SUMS.txt](https://github.com/wonderhate/photo-management/releases/download/v2.7.4-trial.1/SHA256SUMS.txt) | 校验清单 |\n",
        encoding="utf-8",
    )
    (root / "web/README.md").write_text(
        "当前版本为 **2.7.4**\n\n线上 Windows 公开试用版为 2.7.4。\n", encoding="utf-8"
    )
    (root / "docs/README.md").write_text(
        "- [2.7.4 版本验证记录](windows-2.7.4-verification.md)\n", encoding="utf-8"
    )
    (root / "docs/windows-2.7.4-verification.md").write_text("# 2.7.4 版本验证记录\n", encoding="utf-8")
    (root / "docs/storage-paths.md").write_text("当前版本 2.7.4\n", encoding="utf-8")
    (root / "CHANGELOG.md").write_text("## 2.7.4\n", encoding="utf-8")
    (root / "web/frontend/src/browser/windows-release.json").write_text(
        json.dumps(
            {
                "version": "2.7.4",
                "displayVersion": "2.7.4",
                "baseUrl": "https://ai.photomanagement.online/downloads/2.7.4/",
                "fallbackBaseUrl": "https://github.com/wonderhate/photo-management/releases/download/v2.7.4/",
                "releaseUrl": "https://github.com/wonderhate/photo-management/releases/tag/v2.7.4",
                "files": [
                    {"kind": "installer", "name": "PhotoCollection-Setup-2.7.4-x64.exe", "bytes": 10, "sha256": "a" * 64},
                    {"kind": "zip", "name": "PhotoCollection-Windows-2.7.4.zip", "bytes": 20, "sha256": "b" * 64},
                ],
            }
        ),
        encoding="utf-8",
    )
    return root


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

    def test_valid_github_direct_275_metadata(self) -> None:
        direct = {
            "version": "2.7.5",
            "displayVersion": "2.7.5",
            "baseUrl": "https://github.com/wonderhate/photo-management/releases/download/v2.7.5/",
            "releaseUrl": "https://github.com/wonderhate/photo-management/releases/tag/v2.7.5",
            "files": [
                {"kind": "installer", "name": "PhotoCollection-Setup-2.7.5-x64.exe", "bytes": 10, "sha256": "a" * 64},
                {"kind": "zip", "name": "PhotoCollection-Windows-2.7.5-x64.zip", "bytes": 20, "sha256": "b" * 64},
            ],
        }
        self.assertEqual(validate_release_metadata(direct, "2.7.5"), [])

    def test_invalid_base_url_is_rejected(self) -> None:
        broken = json.loads(json.dumps(self.metadata))
        broken["baseUrl"] = "https://example.com/downloads/2.7.4/"
        issues = validate_release_metadata(broken, "2.7.4")
        self.assertTrue(any("baseUrl" in issue for issue in issues), issues)

    def test_version_conflict_is_reported(self) -> None:
        broken = json.loads(json.dumps(self.metadata))
        broken["displayVersion"] = "2.7.3"
        issues = validate_release_metadata(broken, "2.7.4")
        self.assertTrue(any("displayVersion" in issue for issue in issues))

    def test_asset_checklist_is_local_only(self) -> None:
        checklist = render_asset_checklist("2.7.4", self.metadata)
        self.assertIn("PhotoCollection-Setup-2.7.4-x64.exe", checklist)
        self.assertIn("完整 SHA-256", checklist)


class RepositoryTruthTests(unittest.TestCase):
    def test_trial_tag_downloads_without_versioned_checksum_file_pass(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = make_repo(Path(folder))
            _canonical, issues, _sources, _metadata, code = validate_repository(root)
            self.assertEqual(issues, [])
            self.assertEqual(code, 0)

    def test_stale_readme_version_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = make_repo(Path(folder), readme_version="2.7.3")
            _canonical, issues, _sources, _metadata, _code = validate_repository(root)
            self.assertTrue(any("README.md current version" in issue for issue in issues), issues)

    def test_real_repository_has_no_release_truth_conflicts(self) -> None:
        _canonical, issues, _sources, _metadata, code = validate_repository(ROOT)
        self.assertEqual(issues, [])
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
