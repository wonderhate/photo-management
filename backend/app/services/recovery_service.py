"""Folder backup and restore primitives for the local library."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from ..config import DATA
from ..migrations import backup_database
from ..trust_manifest import SCHEMA_VERSION
from . import jobs

PACKAGE_VERSION = 1
MANIFEST = "manifest.json"
FORBIDDEN_PARTS = {"qwen-art-key.dpapi", "qwen-art-key", ".dpapi"}


def _ensure_quiet() -> None:
    active = [job for job in jobs.recent() if job.get("status") in jobs.ACTIVE]
    if active:
        raise ValueError("恢复前请先等待或取消导入、扫描及其它后台任务")


def _path_mapping(path_map: dict[str, str] | None) -> list[tuple[str, str]]:
    mapping = []
    for old, new in (path_map or {}).items():
        if not isinstance(old, str) or not isinstance(new, str) or not old.strip() or not new.strip():
            raise ValueError("路径映射的源路径和目标路径不能为空")
        source, target = Path(old.strip()), Path(new.strip())
        if not source.is_absolute() or not target.is_absolute():
            raise ValueError("路径映射必须使用绝对路径")
        mapping.append((os.path.normcase(str(source.resolve())), str(target.resolve())))
    return sorted(mapping, key=lambda item: len(item[0]), reverse=True)


def _atomic_copy(source: Path, target: Path) -> None:
    temporary = target.parent / f".{target.name}.restore-{uuid4().hex}.tmp"
    try:
        with source.open("rb") as source_stream, temporary.open("wb") as target_stream:
            shutil.copyfileobj(source_stream, target_stream, 1024 * 1024)
            target_stream.flush()
            os.fsync(target_stream.fileno())
        os.replace(temporary, target)
    finally:
        temporary.unlink(missing_ok=True)


def _snapshot_current(target: Path) -> Path | None:
    database = target / "library.db"
    if not database.is_file():
        return None
    rollback = target / "backups" / f"recovery-rollback-{datetime.now(timezone.utc):%Y%m%dT%H%M%S}-{uuid4().hex[:8]}"
    rollback.mkdir(parents=True, exist_ok=False)
    backup_database(database, rollback / "library.db")
    settings = target / "settings.json"
    if settings.is_file():
        shutil.copy2(settings, rollback / settings.name)
    thumbnails = target / "thumbnails"
    if thumbnails.is_dir():
        shutil.copytree(thumbnails, rollback / "thumbnails")
    (rollback / "snapshot.json").write_text(json.dumps({"settings": settings.is_file(), "thumbnails": thumbnails.is_dir()}, ensure_ascii=False), encoding="utf-8")
    return rollback


def _restore_snapshot(target: Path, rollback: Path) -> None:
    _atomic_copy(rollback / "library.db", target / "library.db")
    snapshot = json.loads((rollback / "snapshot.json").read_text("utf-8"))
    settings = target / "settings.json"
    if snapshot.get("settings"):
        shutil.copy2(rollback / "settings.json", settings)
    else:
        settings.unlink(missing_ok=True)
    thumbnails = target / "thumbnails"
    if snapshot.get("thumbnails"):
        shutil.rmtree(thumbnails, ignore_errors=True)
        shutil.copytree(rollback / "thumbnails", thumbnails)
    else:
        shutil.rmtree(thumbnails, ignore_errors=True)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _safe_relative(value: str) -> Path:
    path = Path(value)
    if path.is_absolute() or ".." in path.parts or any(part.lower() in FORBIDDEN_PARTS or part.lower().endswith('.dpapi') for part in path.parts):
        raise ValueError("备份包包含不安全或被禁止的路径")
    return path


def _files(root: Path) -> list[dict]:
    result = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.name == MANIFEST:
            continue
        relative = path.relative_to(root).as_posix()
        _safe_relative(relative)
        result.append({"path": relative, "size": path.stat().st_size, "sha256": _sha256(path)})
    return result


def _manifest(package: Path, include_thumbnails: bool) -> dict:
    return {
        "schema_version": SCHEMA_VERSION,
        "package_version": PACKAGE_VERSION,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "source_data_dir": str(DATA),
        "external_originals_policy": "reference-only-not-copied",
        "dpapi_excluded": True,
        "included_categories": ["database", "settings"] + (["thumbnails"] if include_thumbnails else []),
        "files": _files(package),
    }


def create_package(destination: Path, include_thumbnails: bool = False) -> dict:
    destination = destination.expanduser().resolve()
    if destination.exists():
        raise ValueError("备份目标文件夹已存在")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".photo-backup-", dir=destination.parent) as folder:
        staged = Path(folder) / "package"
        (staged / "data").mkdir(parents=True)
        source_db = DATA / "library.db"
        if not source_db.is_file():
            raise ValueError("照片库数据库不存在")
        backup_database(source_db, staged / "data" / "library.db")
        settings = DATA / "settings.json"
        if settings.is_file():
            shutil.copy2(settings, staged / "data" / settings.name)
        if include_thumbnails and (DATA / "thumbnails").is_dir():
            shutil.copytree(DATA / "thumbnails", staged / "thumbnails")
        manifest = _manifest(staged, include_thumbnails)
        (staged / MANIFEST).write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        staged.rename(destination)
    return validate_package(destination)


def _read_manifest(package: Path) -> dict:
    path = package / MANIFEST
    if not path.is_file():
        raise ValueError("缺少 manifest.json")
    try:
        value = json.loads(path.read_text("utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError("manifest.json 无法读取") from error
    if value.get("package_version") != PACKAGE_VERSION or value.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("备份包版本不兼容")
    if value.get("dpapi_excluded") is not True:
        raise ValueError("备份包必须明确排除 DPAPI 凭据")
    if value.get("external_originals_policy") != "reference-only-not-copied":
        raise ValueError("备份包不能复制原片")
    return value


def validate_package(package: Path) -> dict:
    package = package.expanduser().resolve()
    if not package.is_dir():
        raise ValueError("备份包必须是文件夹")
    manifest = _read_manifest(package)
    actual = {item["path"]: item for item in _files(package)}
    expected = {}
    for item in manifest.get("files", []):
        if set(item) != {"path", "size", "sha256"}:
            raise ValueError("manifest 文件清单格式无效")
        relative = _safe_relative(item["path"]).as_posix()
        if relative in expected:
            raise ValueError("manifest 文件清单重复")
        expected[relative] = item
    if set(actual) != set(expected):
        raise ValueError("备份包文件与 manifest 不一致")
    for relative, item in expected.items():
        path = package / _safe_relative(relative)
        if path.stat().st_size != item["size"] or _sha256(path) != item["sha256"]:
            raise ValueError(f"备份包文件校验失败：{relative}")
    database = package / "data" / "library.db"
    if not database.is_file():
        raise ValueError("备份包缺少 data/library.db")
    with closing(sqlite3.connect(database)) as connection:
        with connection:
            if connection.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise ValueError("备份数据库完整性检查失败")
    return {"valid": True, "package": str(package), "manifest": manifest, "file_count": len(expected)}


def _rewrite_database(source: Path, destination: Path, path_map: dict[str, str] | None) -> dict:
    # SQLite backup collapses any WAL sidecar into the staged database.
    with closing(sqlite3.connect(source)) as source_db, closing(sqlite3.connect(destination)) as destination_db:
        source_db.backup(destination_db)
        destination_db.commit()
    mapping = _path_mapping(path_map)
    rewritten = 0
    with closing(sqlite3.connect(destination)) as connection:
        connection.execute("PRAGMA journal_mode=DELETE")
        with connection:
            tables = {row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if "photos" in tables:
                columns = {row[1] for row in connection.execute("PRAGMA table_info(photos)")}
                for column in ("file_path", "removed_original_path", "source_directory"):
                    if column not in columns:
                        continue
                    for rowid, value in connection.execute(f"SELECT rowid,{column} FROM photos WHERE {column} IS NOT NULL"):
                        current = str(Path(value).resolve())
                        normalized = os.path.normcase(current)
                        for old, new in mapping:
                            if normalized == old or normalized.startswith(old + os.sep):
                                suffix = os.path.relpath(current, old) if normalized != old else ''
                                replacement = str(Path(new) / suffix)
                                connection.execute(f"UPDATE photos SET {column}=? WHERE rowid=?", (replacement, rowid))
                                rewritten += 1
                                break
            connection.commit()
            if connection.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise ValueError("路径重写后的数据库完整性检查失败")
    return {"path_rewrites": rewritten, "target_database": str(destination)}


def preview_restore(package: Path, path_map: dict[str, str] | None = None, target_data_dir: Path | None = None) -> dict:
    _ensure_quiet()
    checked = validate_package(package)
    with TemporaryDirectory(prefix=".photo-restore-preview-") as folder:
        result = _rewrite_database(Path(package).resolve() / "data" / "library.db", Path(folder) / "library.db", path_map)
        result.update({"valid": True, "preview": True, "package": checked["package"], "target_data_dir": str(target_data_dir or DATA)})
        return result


def restore_package(package: Path, path_map: dict[str, str] | None = None, target_data_dir: Path | None = None) -> dict:
    _ensure_quiet()
    checked = validate_package(package)
    target = (target_data_dir or DATA).expanduser().resolve()
    target.mkdir(parents=True, exist_ok=True)
    rollback_path = _snapshot_current(target)
    with TemporaryDirectory(prefix=".photo-restore-stage-", dir=target.parent) as folder:
        staged = Path(folder)
        restored = _rewrite_database(Path(package).resolve() / "data" / "library.db", staged / "library.db", path_map)
        monitor_stopped = False
        try:
            _ensure_quiet()
            from ..models import engine
            from . import scan_service
            scan_service.stop_monitor()
            monitor_stopped = True
            engine.dispose()
            for sidecar in (target / "library.db-wal", target / "library.db-shm"):
                sidecar.unlink(missing_ok=True)
            _atomic_copy(staged / "library.db", target / "library.db")
            settings = Path(package).resolve() / "data" / "settings.json"
            if settings.is_file():
                shutil.copy2(settings, target / "settings.json")
            if (Path(package).resolve() / "thumbnails").is_dir():
                shutil.copytree(Path(package).resolve() / "thumbnails", target / "thumbnails", dirs_exist_ok=True)
            scan_service.start_monitor()
            monitor_stopped = False
        except Exception:
            if rollback_path and rollback_path.is_dir():
                _restore_snapshot(target, rollback_path)
            if monitor_stopped:
                scan_service.start_monitor()
            raise
    return {"valid": True, "restored": True, "package": checked["package"], "rollback_path": str(rollback_path) if rollback_path else None, **restored}
