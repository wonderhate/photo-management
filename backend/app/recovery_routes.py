import sqlite3
from pathlib import Path

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from .services import recovery_service

router = APIRouter(prefix="/api/recovery", tags=["backup and recovery"])


class BackupRequest(BaseModel):
    destination: str = Field(min_length=1, max_length=4096)
    include_thumbnails: bool = False


class RestoreRequest(BaseModel):
    package: str = Field(min_length=1, max_length=4096)
    target_data_dir: str | None = Field(default=None, max_length=4096)
    path_map: dict[str, str] = Field(default_factory=dict, max_length=100)


def _call(function, *args, **kwargs):
    try:
        return function(*args, **kwargs)
    except (OSError, ValueError, KeyError, TypeError, sqlite3.Error) as error:
        raise HTTPException(422, str(error)) from error


@router.post("/backups", status_code=201)
def create_backup(payload: BackupRequest):
    return _call(recovery_service.create_package, Path(payload.destination), payload.include_thumbnails)


@router.post("/backups/validate")
def validate_backup(payload: RestoreRequest):
    return _call(recovery_service.validate_package, Path(payload.package))


@router.post("/restore/preview")
def restore_preview(payload: RestoreRequest):
    target = Path(payload.target_data_dir) if payload.target_data_dir else None
    return _call(recovery_service.preview_restore, Path(payload.package), payload.path_map, target)


@router.post("/restore")
def restore(payload: RestoreRequest):
    target = Path(payload.target_data_dir) if payload.target_data_dir else None
    return _call(recovery_service.restore_package, Path(payload.package), payload.path_map, target)
