"""Local-only operations exposed exclusively inside a synthetic demo child process."""
import hashlib
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from .config import EXPORTS
from .services import export_registry

router = APIRouter(prefix='/api/demo-session', tags=['isolated demo child'])
MAX_DEMO_EXPORT_BYTES = 25 * 1024 * 1024


@router.post('/exports', status_code=201)
def save_demo_export(
    file: UploadFile = File(...),
    width: int = Form(...),
    height: int = Form(...),
    format: str = Form(...),
):
    if format not in ('png', 'jpg'):
        raise HTTPException(422, '示例仅支持 PNG 或 JPG')
    if not (0 < width <= 20000 and 0 < height <= 20000):
        raise HTTPException(422, '示例导出尺寸无效')
    extension = 'jpg' if format == 'jpg' else 'png'
    data = file.file.read(MAX_DEMO_EXPORT_BYTES + 1)
    if not data or len(data) > MAX_DEMO_EXPORT_BYTES:
        raise HTTPException(413, '示例导出为空或超过 25 MiB')
    signature = b'\x89PNG\r\n\x1a\n' if extension == 'png' else b'\xff\xd8\xff'
    if not data.startswith(signature):
        raise HTTPException(422, '示例导出内容与格式不符')
    name = f'{uuid4()}.{extension}'
    target: Path = EXPORTS / name
    target.write_bytes(data)
    url = export_registry.register(target, hashlib.sha256(data).hexdigest())
    return {
        'url': url,
        'file_name': f'lumina-demo-edited.{extension}',
        'width': width,
        'height': height,
        'format': format,
    }
