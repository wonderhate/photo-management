import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts' / 'check_shared_ui_baseline.py'
ADAPTER_RULE = 'runtime implementation differences; shared export signatures and error types remain contract-checked'
APP_RULE = 'BrowserLibraryContext and browser runtime routing only'


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest()


class SharedUIBaselineTests(unittest.TestCase):
    def run_gate(self, root: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), '--root', str(root)],
            text=True, capture_output=True, check=False,
        )

    def make_repo(self, base: Path) -> Path:
        root = base / 'repo'
        desktop = root / 'frontend' / 'src'
        browser = root / 'web' / 'frontend' / 'src'
        docs = root / 'docs'
        desktop.mkdir(parents=True)
        browser.mkdir(parents=True)
        docs.mkdir()
        rows = []
        for number in range(1, 21):
            relative = f'file{number}.tsx'
            desktop_file = desktop / relative
            browser_file = browser / relative
            desktop_file.write_text(f'export const value{number} = {number};\n', encoding='utf-8', newline='\n')
            browser_file.write_text(
                desktop_file.read_text(encoding='utf-8')
                + ('// BrowserLibraryContext\n' if number == 1 else ''),
                encoding='utf-8', newline='\n',
            )
            conclusion = '独占' if number in (6, 7) else '适配' if number == 1 else '收敛'
            allowed = ADAPTER_RULE if number in (6, 7) else APP_RULE if number == 1 else 'runtime adapter or platform capability only' if conclusion == '适配' else 'none without ADR update'
            ci_rule = 'runtime-adapter-contract' if number in (6, 7) else 'hash-and-adapter-contract' if conclusion == '适配' else 'hash-and-contract'
            rows.append({
                'id': number,
                'desktop_path': f'frontend/src/{relative}',
                'browser_path': f'web/frontend/src/{relative}',
                'desktop_sha256': digest(desktop_file),
                'browser_sha256': digest(browser_file),
                'owner': 'Antigravity',
                'conclusion': conclusion,
                'allowed_differences': allowed,
                'ci_rule': ci_rule,
                'target_stage': 'M1-B',
            })
        (docs / 'shared-ui-freeze-v1.json').write_text(json.dumps({'schema_version': 1, 'rows': rows}, ensure_ascii=False), encoding='utf-8')
        changed = rows[0]
        classification = (
            '# synthetic classification\n\n'
            f"| `file1.tsx` | `{changed['desktop_sha256']}` | `{changed['browser_sha256']}` | 适配 | test |\n\n"
            '## web-only\n\n'
            '| 相对路径 | M0 结论 | 处理理由 |\n'
            '| --- | --- | --- |\n'
            '| `browser/only.ts` | 独占 | synthetic |\n'
        )
        (docs / 'shared-ui-diff-classification.md').write_text(classification, encoding='utf-8')
        only = browser / 'browser' / 'only.ts'
        only.parent.mkdir()
        only.write_text('export {};\n', encoding='utf-8')
        common = desktop / 'common.ts'
        common.write_text('export {};\n', encoding='utf-8')
        (browser / 'common.ts').write_text(common.read_text(encoding='utf-8'), encoding='utf-8')
        self.write_adr(root, rows)
        return root

    def write_adr(self, root: Path, rows: list[dict]) -> None:
        lines = [
            '# synthetic ADR', '## 首批 20 个关键文件冻结表',
            '| # | 桌面路径 | 浏览器路径 | desktop SHA-256 | browser SHA-256 | owner | 允许差异 | CI 规则 | 目标阶段 |',
            '| ---: | --- | --- | --- | --- | --- | --- | --- | --- |',
        ]
        for row in rows:
            lines.append(
                f"| {row['id']} | `{row['desktop_path']}` | `{row['browser_path']}` | "
                f"`{row['desktop_sha256']}` | `{row['browser_sha256']}` | {row['owner']} | "
                f"{row['allowed_differences']} | `{row['ci_rule']}` | {row['target_stage']} |"
            )
        lines.append('## 三方签核留位\n')
        (root / 'docs' / 'shared-ui-source-boundary-adr.md').write_text('\n'.join(lines), encoding='utf-8')

    def assert_rejected(self, root: Path, expected: str) -> None:
        result = self.run_gate(root)
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(expected, result.stdout + result.stderr)

    def test_current_repository_baseline_passes(self) -> None:
        result = self.run_gate(ROOT)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_frozen_file_with_only_line_ending_differences_passes(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = self.make_repo(Path(folder))
            path = root / 'frontend/src/file2.tsx'
            path.write_bytes(path.read_bytes().replace(b'\n', b'\r\n'))
            result = self.run_gate(root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_frozen_file_with_content_and_line_ending_differences_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = self.make_repo(Path(folder))
            (root / 'frontend/src/file2.tsx').write_bytes(b'export const value2 = 3;\r\n')
            self.assert_rejected(root, 'classification mismatch')

    def test_unregistered_difference_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = self.make_repo(Path(folder))
            (root / 'frontend' / 'src' / 'common.ts').write_text('changed\n', encoding='utf-8')
            self.assert_rejected(root, 'classification mismatch')

    def test_adr_drift_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = self.make_repo(Path(folder))
            path = root / 'docs' / 'shared-ui-source-boundary-adr.md'
            path.write_text(path.read_text(encoding='utf-8').replace('Antigravity', 'Codex', 1), encoding='utf-8')
            self.assert_rejected(root, 'ADR mismatch row 1')

    def test_web_only_list_drift_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = self.make_repo(Path(folder))
            extra = root / 'web' / 'frontend' / 'src' / 'browser' / 'extra.ts'
            extra.write_text('export {};\n', encoding='utf-8')
            self.assert_rejected(root, 'web-only mismatch')

    def test_exclusive_adapter_rule_regression_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = self.make_repo(Path(folder))
            for relative in ('docs/shared-ui-freeze-v1.json', 'docs/shared-ui-source-boundary-adr.md'):
                path = root / relative
                path.write_text(
                    path.read_text(encoding='utf-8')
                    .replace(ADAPTER_RULE, 'none without ADR update')
                    .replace('runtime-adapter-contract', 'hash-and-contract'),
                    encoding='utf-8',
                )
            self.assert_rejected(root, 'exclusive adapter rule row 6')


if __name__ == '__main__':
    unittest.main()
