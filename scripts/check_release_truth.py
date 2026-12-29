#!/usr/bin/env python3
"""Check repository release metadata only. Never performs network requests."""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path
from typing import Any
SHA256_RE=re.compile(r"^[0-9a-f]{64}$")
SEMVER_RE=re.compile(r"^\d+\.\d+\.\d+$")

def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")
def read_json(path: Path) -> dict[str, Any]:
    value=json.loads(read_text(path))
    if not isinstance(value,dict): raise ValueError(f"{path} must contain an object")
    return value

def validate_release_metadata(metadata: dict[str, Any], expected: str) -> list[str]:
    issues=[]
    for field in ("version","displayVersion"):
        if metadata.get(field)!=expected: issues.append(f"release.json field={field} expected={expected} actual={metadata.get(field)!r}")
    github_base = f"https://github.com/wonderhate/photo-management/releases/download/v{expected}/"
    mirror_base = f"https://ai.photomanagement.online/downloads/{expected}/"
    release_url = f"https://github.com/wonderhate/photo-management/releases/tag/v{expected}"
    if metadata.get("releaseUrl") != release_url:
        issues.append(f"release.json field=releaseUrl expected={release_url} actual={metadata.get('releaseUrl')!r}")
    base_url = metadata.get("baseUrl")
    fallback_url = metadata.get("fallbackBaseUrl")
    if base_url == mirror_base:
        if fallback_url != github_base:
            issues.append(f"release.json field=fallbackBaseUrl expected={github_base} actual={fallback_url!r}")
    elif base_url == github_base:
        if fallback_url not in (None, github_base):
            issues.append(f"release.json field=fallbackBaseUrl expected={github_base} or omitted actual={fallback_url!r}")
    else:
        issues.append(f"release.json field=baseUrl expected={mirror_base} or {github_base} actual={base_url!r}")
    files=metadata.get("files")
    if not isinstance(files,list): return issues+["release.json field=files must be a list"]
    expected_files={
        "installer":(f"PhotoCollection-Setup-{expected}-x64.exe",),
        "zip":(f"PhotoCollection-Windows-{expected}.zip",f"PhotoCollection-Windows-{expected}-x64.zip"),
    }
    seen=set()
    for i,item in enumerate(files):
        if not isinstance(item,dict): issues.append(f"release.json files[{i}] is not an object"); continue
        kind,name=item.get("kind"),item.get("name")
        if kind not in expected_files: issues.append(f"release.json files[{i}].kind is unknown: {kind!r}"); continue
        if kind in seen: issues.append(f"release.json duplicate kind={kind}")
        seen.add(kind)
        if name not in expected_files[kind]: issues.append(f"release.json files[{i}].name expected one of {expected_files[kind]} actual={name!r}")
        if not isinstance(item.get("bytes"),int) or item["bytes"]<=0: issues.append(f"release.json files[{i}].bytes must be positive integer")
        if not isinstance(item.get("sha256"),str) or not SHA256_RE.fullmatch(item["sha256"]): issues.append(f"release.json files[{i}].sha256 must be 64 lowercase hex characters")
    for kind in expected_files:
        if kind not in seen: issues.append(f"release.json missing required asset kind={kind}")
    return issues

def collect_version_sources(root: Path):
    backend=read_text(root/"backend/version.py")
    match=re.search(r"VERSION\s*=\s*['\"]([^'\"]+)['\"]",backend)
    canonical=match.group(1) if match else None
    sources={"backend/version.py":canonical}
    for rel in ("package.json","frontend/package.json","web/package.json","web/frontend/package.json"):
        sources[f"{rel}.version"]=read_json(root/rel).get("version")
    for rel in ("package-lock.json","frontend/package-lock.json","web/frontend/package-lock.json"):
        data=read_json(root/rel); sources[f"{rel}.version"]=data.get("version"); sources[f"{rel}.packages[''].version"]=data.get("packages",{}).get("",{}).get("version")
    readme=read_text(root/"README.md")
    m=re.search(r"当前版本\s*\*\*(\d+\.\d+\.\d+)\*\*",readme); sources["README.md current version"]=m.group(1) if m else None
    webreadme=read_text(root/"web/README.md"); m=re.search(r"当前版本为\s*\*\*(\d+\.\d+\.\d+)\*\*",webreadme); sources["web/README.md current version"]=m.group(1) if m else None
    docs=read_text(root/"docs/README.md"); m=re.search(r"\[(\d+\.\d+\.\d+) 版本验证记录\]\((windows-[^)]+\.md)\)",docs); sources["docs/README.md latest verification link"]=m.group(1) if m else None
    if m:
        target=root/"docs"/m.group(2); sources["docs/README.md verification file"]=str(target.exists()); sources["docs/README.md verification title"]=read_text(target).splitlines()[0] if target.exists() and read_text(target).splitlines() else None
    storage=read_text(root/"docs/storage-paths.md"); m=re.search(r"当前版本\s*(\d+\.\d+\.\d+)",storage); sources["docs/storage-paths.md current version"]=m.group(1) if m else None
    changelog=read_text(root/"CHANGELOG.md"); m=re.search(r"^## (\d+\.\d+\.\d+)(?:\s|·)",changelog,re.M); sources["CHANGELOG.md latest version"]=m.group(1) if m else None
    release=read_json(root/"web/frontend/src/browser/windows-release.json")
    sources["windows-release.json version"]=release.get("version"); sources["windows-release.json displayVersion"]=release.get("displayVersion")
    return canonical,sources,release

def validate_repository(root: Path):
    try: canonical,sources,release=collect_version_sources(root)
    except (OSError,ValueError,json.JSONDecodeError,UnicodeError) as exc: return None,[f"input error: {exc}"],{},None,2
    issues=[]
    if not canonical or not SEMVER_RE.fullmatch(canonical): issues.append("backend/version.py VERSION is missing or invalid")
    else:
        canonical_tuple = tuple(int(part) for part in canonical.split("."))
        linked_version = sources.get("docs/README.md latest verification link")
        for source,actual in sources.items():
            if source == "docs/README.md latest verification link":
                if not actual or not SEMVER_RE.fullmatch(actual):
                    issues.append(f"source={source} expected semver <= {canonical} actual={actual!r}")
                elif tuple(int(part) for part in actual.split(".")) > canonical_tuple:
                    issues.append(f"source={source} expected <= {canonical} actual={actual!r}")
            elif source.endswith("verification file"):
                if actual!="True": issues.append(f"source={source} expected existing file")
            elif source.endswith("verification title"):
                expected_title = f"# {linked_version} 版本验证记录" if linked_version else f"# {canonical} 版本验证记录"
                if actual != expected_title: issues.append(f"source={source} expected title {expected_title!r} actual={actual!r}")
            elif actual!=canonical: issues.append(f"source={source} expected={canonical} actual={actual!r}")
    issues.extend(validate_release_metadata(release,canonical or ""))
    readme=read_text(root/"README.md")
    # Public downloads are the installer plus the unversioned checksum list; the
    # release tag may be v<version> or a v<version>-trial.N pre-release.
    for pattern,label in ((rf"PhotoCollection-Setup-{re.escape(canonical or '')}-x64\.exe","PhotoCollection-Setup-<version>-x64.exe"),(r"SHA256SUMS\.txt","SHA256SUMS.txt")):
        if not re.search(pattern,readme): issues.append(f"README.md missing canonical download asset marker {label}")
    for pattern in (r"docker build -t photo-management:(\d+\.\d+\.\d+)",r"verify_installer\.py releases/PhotoCollection-Setup-(\d+\.\d+\.\d+)-x64\.exe",r"Windows (\d+\.\d+\.\d+) 为公开试用"):
        for m in re.finditer(pattern,readme):
            if m.group(1)!=canonical: issues.append(f"README.md stale current declaration {m.group(0)}")
    web=read_text(root/"web/README.md"); m=re.search(r"线上 Windows 公开试用版为\s*(\d+\.\d+\.\d+)",web)
    if m and m.group(1)!=canonical: issues.append(f"web/README.md stale online release {m.group(1)}")
    return canonical,issues,sources,release,1 if issues else 0

def render_asset_checklist(version,metadata):
    lines=[f"- 版本：{version}","- 本地元数据校验不代表线上资产已发布或可下载。","- 发布前人工/CI 需核对 tag、HEAD 200、Range 206、完整 SHA-256（下载后复核）、下载页信息、回退版本，并记录时间、地址、HTTP 结果和执行人。",f"- 发布页：{metadata.get('releaseUrl','待填写')}",f"- 直连目录：{metadata.get('baseUrl','待填写')}",f"- GitHub 备用目录：{metadata.get('fallbackBaseUrl','待填写')}"]
    for item in metadata.get("files",[]): lines.append(f"- 资产 {item.get('name','未知')}，字节数 {item.get('bytes','待核对')}，SHA-256 {item.get('sha256','待核对')}")
    return "\n".join(lines)

def main(argv=None):
    parser=argparse.ArgumentParser(description="Validate local PhotoCollection release truth without network access")
    parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[1]); args=parser.parse_args(argv)
    canonical,issues,sources,metadata,code=validate_repository(args.root.resolve())
    if canonical:
        print(f"release truth version={canonical}")
        for source,value in sources.items(): print(f"source {source}={value}")
        if metadata: print("release asset checklist\n"+render_asset_checklist(canonical,metadata))
    if issues:
        print("release truth conflicts",file=sys.stderr)
        for issue in issues: print(f"CONFLICT {issue}",file=sys.stderr)
        return code or 1
    print("release truth check passed"); return 0
if __name__=="__main__": raise SystemExit(main())
