import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from backend.app.config import DATA
from backend.app.services import qwen_ledger, recovery_service
from backend.app import source_health
from backend.app.services.qwen_ledger import event
from backend.app.models import Session, Photo
from backend.tests.test_library import import_paths


def test_recovery_backup_preview_restore_and_rollback(client, image_factory, tmp_path):
    original = image_factory('m1a.jpg')
    import_paths(client, [original])
    package = tmp_path / 'backup-package'
    created = recovery_service.create_package(package, include_thumbnails=True)
    assert created['valid'] and (package / 'manifest.json').is_file()
    assert not list(package.rglob('*.dpapi'))
    photo = client.get('/api/photos').json()['photos'][0]
    preview = recovery_service.preview_restore(package, {str(original.parent): str(tmp_path / 'relocated')}, DATA)
    assert preview['preview'] and preview['path_rewrites'] >= 1
    restored = recovery_service.restore_package(package, {str(original.parent): str(tmp_path / 'relocated')}, DATA)
    assert restored['restored']
    assert Path(restored['rollback_path']).is_dir()
    with Session() as session:
        value = session.get(Photo, photo['id'])
        assert value.file_path.startswith(str(tmp_path / 'relocated'))
    with pytest.raises(ValueError):
        recovery_service.validate_package(package / 'missing')


def test_source_health_and_qwen_ledger_retention(tmp_path, monkeypatch):
    path = tmp_path / 'source.jpg'; path.write_bytes(b'synthetic')
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    assert source_health.inspect(path, digest, digest)['state'] == 'healthy'
    assert source_health.inspect(path, digest, 'f' * 64)['state'] == 'changed'
    assert source_health.inspect(tmp_path / 'gone.jpg', digest, None)['state'] == 'missing'
    monkeypatch.setattr(Path, 'is_file', lambda self: (_ for _ in ()).throw(OSError('synthetic unreadable')))
    assert source_health.inspect(path, digest, digest)['state'] == 'unreadable'
    monkeypatch.undo()
    monkeypatch.setattr(qwen_ledger, 'DETAILS', tmp_path / 'ledger' / 'events.jsonl')
    monkeypatch.setattr(qwen_ledger, 'MONTHLY', tmp_path / 'ledger' / 'monthly.json')
    old = datetime.now(timezone.utc) - timedelta(days=400)
    qwen_ledger.record(event('old-request', qwen_ledger.payload_hash({'old': True}), called_at=old, model='old-model'))
    qwen_ledger.record(event('synthetic-request', qwen_ledger.payload_hash({'model': 'qwen-image-3.0'}),
                             status='succeeded', model='qwen-image-3.0', usage={'input_tokens': 4},
                             cost=0.01, cost_evidence='synthetic provider usage'))
    assert qwen_ledger.query_details(limit=10)[0]['request_id'] == 'synthetic-request'
    assert all(item['request_id'] != 'old-request' for item in qwen_ledger.query_details(limit=10))
    months = qwen_ledger.query_monthly()
    assert any(item['models'].get('old-model') == 1 for item in months)
    assert any(item['estimated_cost'] == 0.01 for item in months)
    duplicate = qwen_ledger.record(event('synthetic-request', qwen_ledger.payload_hash({'different': True}), cost=9))
    assert duplicate['estimated_cost'] == 0.01


def test_recovery_failure_rolls_back_database_settings_and_thumbnails(client, image_factory, tmp_path, monkeypatch):
    original = image_factory('rollback.jpg')
    import_paths(client, [original])
    package = tmp_path / 'backup-package'
    recovery_service.create_package(package, include_thumbnails=True)
    old_settings = DATA / 'settings.json'
    old_settings.write_text('{"synthetic":"before"}', encoding='utf-8')
    before = (DATA / 'thumbnails').exists()
    real_copytree = recovery_service.shutil.copytree
    package_thumbnails = (package / 'thumbnails').resolve()
    def fail_package_thumbnails(source, destination, *args, **kwargs):
        if Path(source).resolve() == package_thumbnails:
            raise OSError('synthetic thumbnail failure')
        return real_copytree(source, destination, *args, **kwargs)
    monkeypatch.setattr(recovery_service.shutil, 'copytree', fail_package_thumbnails)
    with pytest.raises(OSError):
        recovery_service.restore_package(package, {}, DATA)
    assert json.loads(old_settings.read_text('utf-8')) == {'synthetic': 'before'}
    assert (DATA / 'thumbnails').exists() == before


def test_recovery_rejects_active_jobs_tampering_traversal_and_bad_path_maps(client, image_factory, tmp_path, monkeypatch):
    original = image_factory('invalid-package.jpg')
    import_paths(client, [original])
    package = tmp_path / 'backup-package'
    recovery_service.create_package(package)
    monkeypatch.setattr(recovery_service.jobs, 'recent', lambda: [{'status': 'running', 'kind': 'import'}])
    with pytest.raises(ValueError, match='后台任务'):
        recovery_service.preview_restore(package)
    monkeypatch.undo()
    assert client.post('/api/recovery/backups/validate', json={'package': str(package)}).status_code == 200
    manifest = json.loads((package / 'manifest.json').read_text('utf-8'))
    manifest['files'][0]['path'] = '../escape.db'
    (package / 'manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
    assert client.post('/api/recovery/backups/validate', json={'package': str(package)}).status_code == 422
    manifest['files'][0]['path'] = 'data/library.db'
    manifest['files'][0]['sha256'] = '0' * 64
    (package / 'manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
    assert client.post('/api/recovery/backups/validate', json={'package': str(package)}).status_code == 422
    with pytest.raises(ValueError):
        recovery_service._path_mapping({'': str(tmp_path / 'target')})
    with pytest.raises(ValueError):
        recovery_service._path_mapping({str(tmp_path): ''})
    (package / 'secret.dpapi').write_bytes(b'synthetic credential')
    with pytest.raises(ValueError, match='DPAPI|禁止'):
        recovery_service.validate_package(package)
