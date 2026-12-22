#!/usr/bin/env python3
"""Fail when shared UI classification, ADR, or the 20-file freeze drifts."""
import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADAPTER_CI_RULE = 'runtime-adapter-contract'


def content(path: Path) -> bytes:
    """Ignore checkout line endings so Windows and Linux agree on the baseline."""
    return path.read_bytes().replace(b'\r\n', b'\n')


def sha(path: Path) -> str:
    return hashlib.sha256(content(path)).hexdigest()


def plain(value: str) -> str:
    value = value.strip()
    return value[1:-1] if len(value) >= 2 and value[0] == value[-1] == '`' else value


def adr_rows(root: Path) -> dict[int, dict[str, str]]:
    text = (root / 'docs/shared-ui-source-boundary-adr.md').read_text(encoding='utf-8')
    result = {}
    for line in text.splitlines():
        if not re.match(r'^\|\s*\d+\s*\|', line):
            continue
        cells = [plain(cell) for cell in line.strip().strip('|').split('|')]
        if len(cells) != 9:
            raise SystemExit(f'ADR column count: {line}')
        row = dict(zip(
            ('id', 'desktop_path', 'browser_path', 'desktop_sha256', 'browser_sha256',
             'owner', 'allowed_differences', 'ci_rule', 'target_stage'),
            cells,
        ))
        result[int(row['id'])] = row
    return result


def check(root: Path) -> str:
    desktop = root / 'frontend/src'
    browser = root / 'web/frontend/src'
    files = lambda base: {p.relative_to(base).as_posix(): p for p in base.rglob('*') if p.is_file()}
    d, b = files(desktop), files(browser)
    same = sorted(set(d) & set(b))
    actual = {x for x in same if content(d[x]) != content(b[x])}
    webonly = set(b) - set(d)
    text = (root / 'docs/shared-ui-diff-classification.md').read_text(encoding='utf-8')
    listed = set(re.findall(r'^\| `([^`]+)` \| `(?:[0-9a-f]{64})` \| `(?:[0-9a-f]{64})` \|', text, re.M))
    if listed != actual:
        raise SystemExit(f'classification mismatch listed={len(listed)} actual={len(actual)}')
    listed_webonly = set(re.findall(r'^\| `([^`]+)` \| 独占 \|', text, re.M))
    if listed_webonly != webonly:
        raise SystemExit(f'web-only mismatch listed={len(listed_webonly)} actual={len(webonly)}')
    for rel in actual:
        if sha(d[rel]) not in text or sha(b[rel]) not in text:
            raise SystemExit(f'missing hash {rel}')

    freeze = json.loads((root / 'docs/shared-ui-freeze-v1.json').read_text(encoding='utf-8'))
    rows = freeze.get('rows', [])
    if len(rows) != 20:
        raise SystemExit(f'freeze row count {len(rows)}')
    documented = adr_rows(root)
    if len(documented) != 20:
        raise SystemExit(f'ADR row count {len(documented)}')
    for row in rows:
        number = row['id']
        dp, bp = root / row['desktop_path'], root / row['browser_path']
        if not dp.is_file() or not bp.is_file():
            raise SystemExit(f'missing frozen path {row}')
        if sha(dp) != row['desktop_sha256'] or sha(bp) != row['browser_sha256']:
            raise SystemExit(f'freeze hash drift {number}')
        for key in ('owner', 'allowed_differences', 'ci_rule', 'target_stage'):
            if not row.get(key):
                raise SystemExit(f'missing {key} row {number}')
        expected = documented.get(number)
        compared = ('desktop_path', 'browser_path', 'desktop_sha256', 'browser_sha256',
                    'owner', 'allowed_differences', 'ci_rule', 'target_stage')
        if expected is None or any(expected.get(key) != row.get(key) for key in compared):
            raise SystemExit(f'ADR mismatch row {number}')
        if row.get('conclusion') == '独占' and (
            row['ci_rule'] != ADAPTER_CI_RULE
            or row['allowed_differences'] == 'none without ADR update'
        ):
            raise SystemExit(f'exclusive adapter rule row {number}')
    first = rows[0]
    if first.get('conclusion') != '适配' or 'BrowserLibraryContext' not in first['allowed_differences']:
        raise SystemExit('App browser runtime difference is not registered row 1')
    return f'OK classification raw_diff={len(actual)} web_only={len(webonly)} freeze_rows={len(rows)} adr_rows={len(documented)}'


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=ROOT)
    args = parser.parse_args(argv)
    print(check(args.root.resolve()))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
