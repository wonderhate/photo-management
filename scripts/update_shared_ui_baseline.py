#!/usr/bin/env python3
"""Refresh hashes and counts after a reviewed shared UI change; conclusions stay manual."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_shared_ui_baseline import ROOT, check, content, sha  # noqa: E402


def save(path: Path, text: str) -> None:
    newline = '\r\n' if b'\r\n' in path.read_bytes() else '\n'
    path.write_bytes(text.replace('\r\n', '\n').replace('\n', newline).encode('utf-8'))


def main() -> int:
    desktop, browser = ROOT / 'frontend/src', ROOT / 'web/frontend/src'
    d, b = ({p.relative_to(base).as_posix(): p for p in base.rglob('*') if p.is_file()} for base in (desktop, browser))
    different = sorted(x for x in set(d) & set(b) if content(d[x]) != content(b[x]))
    path = ROOT / 'docs/shared-ui-diff-classification.md'
    lines = path.read_text(encoding='utf-8').splitlines()
    pattern = re.compile(r'^\| `([^`]+)` \| `[0-9a-f]{64}` \| `[0-9a-f]{64}` \| (\S+) \| (.*) \|$')
    known = {m[1]: (m[2], m[3]) for m in map(pattern.match, lines) if m}
    unknown = [x for x in different if x not in known]
    if unknown:
        raise SystemExit('classify these files manually first: ' + ', '.join(unknown))
    first = next(i for i, line in enumerate(lines) if pattern.match(line))
    rows = [f'| `{x}` | `{sha(d[x])}` | `{sha(b[x])}` | {known[x][0]} | {known[x][1]} |' for x in different]
    lines = lines[:first] + rows + [line for line in lines[first:] if not pattern.match(line)]
    text = re.sub(r'\n{3,}', '\n\n', '\n'.join(lines) + '\n')
    count = {name: sum(known[x][0] == name for x in different) for name in ('保留', '收敛', '适配', '独占')}
    for name, value in count.items():
        text = re.sub(rf'^- {name}：\d+', f'- {name}：{value}', text, flags=re.M)
    for label, value in (('`frontend/src` 文件数', len(d)), ('`web/frontend/src` 文件数', len(b)), ('同名文件', len(set(d) & set(b)))):
        text = text.replace(re.search(rf'^- {re.escape(label)}：\d+', text, re.M)[0], f'- {label}：{value}')
    text = re.sub(r'^- (原始字节|内容)差异：\d+', f'- 内容差异：{len(different)}', text, flags=re.M)
    text = re.sub(r'同名差异文件（\d+ 个）', f'同名差异文件（{len(different)} 个）', text)
    text = text.replace('同名文件的原始字节 SHA-256', '同名文件的 SHA-256（忽略 CRLF / LF 换行差异）')
    save(path, text)

    freeze = ROOT / 'docs/shared-ui-freeze-v1.json'
    data, adr_path = json.loads(freeze.read_text(encoding='utf-8')), ROOT / 'docs/shared-ui-source-boundary-adr.md'
    adr = adr_path.read_text(encoding='utf-8')
    for row in data['rows']:
        old = f"`{row['desktop_sha256']}` | `{row['browser_sha256']}`"
        row['desktop_sha256'], row['browser_sha256'] = sha(ROOT / row['desktop_path']), sha(ROOT / row['browser_path'])
        cell = f"`{row['desktop_path']}` | `{row['browser_path']}` | "
        if cell + old not in adr:
            raise SystemExit(f"ADR row {row['id']} does not match the freeze file")
        adr = adr.replace(cell + old, cell + f"`{row['desktop_sha256']}` | `{row['browser_sha256']}`")
    indent = 2 if '\n' in freeze.read_text(encoding='utf-8').strip() else None
    save(freeze, json.dumps(data, ensure_ascii=False, indent=indent) + '\n')
    save(adr_path, adr)
    print(check(ROOT))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
