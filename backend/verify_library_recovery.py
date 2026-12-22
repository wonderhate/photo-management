"""Exercise real synthetic imports and complete library recovery without a private library."""
import argparse
from contextlib import closing
from datetime import datetime, timezone
import hashlib
from io import BytesIO
import json
import math
import os
from pathlib import Path
import platform
import shutil
import sqlite3
import statistics
import subprocess
import sys
import time
from unittest.mock import patch
from uuid import uuid4

PROJECT = Path(__file__).resolve().parents[1]
ARTIFACTS = PROJECT / '.test-artifacts'
SYNTHETIC_KEY = 'synthetic-recovery-only-no-service-account'
NEUTRAL = dict(
    version=1, exposure=0, contrast=0, highlights=0, shadows=0, temperature=0, tint=0,
    saturation=0, hue=0, hslSaturation=0, lightness=0, curve=[0, .25, .5, .75, 1],
    rotation=0, flipX=False, flipY=False, crop=dict(x=0, y=0, width=1, height=1),
    sharpen=0, denoise=0, match=0, preserveLuminance=True,
)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def write_json(path, value):
    with path.open('x', encoding='utf-8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)


def isolated_environment(library, workspace):
    environment = {
        key: value for key, value in os.environ.items()
        if not key.startswith('PHOTO_') and key not in ('DASHSCOPE_API_KEY', 'OPENAI_API_KEY')
    }
    environment.update(
        PHOTO_DATA_DIR=str(library), PHOTO_EXPORT_DIR=str(library / 'exports'),
        PHOTO_MODELS_DIR=str(workspace / 'empty-models'),
        PHOTO_LIBRARY_CONFIG=str(workspace / 'isolated-config.json'),
        PHOTO_AUTOLOAD_AI='0', PYTHONIOENCODING='utf-8',
    )
    return environment


def fixture_bytes(index, size=(96, 64)):
    from PIL import Image, TiffImagePlugin
    image = Image.new('RGB', size, (index % 24 * 10, 80, 170))
    exif = Image.Exif()
    for key, value in {
        271: 'Synthetic', 272: 'Recovery probe camera', 42036: f'Probe lens {index % 2}',
        36867: f'2026:{index % 12 + 1:02}:{index % 28 + 1:02} 18:24:00',
        33437: TiffImagePlugin.IFDRational(28, 10),
        33434: TiffImagePlugin.IFDRational(1, 500),
        34855: 100, 37386: TiffImagePlugin.IFDRational(35), 274: 1,
    }.items():
        exif[key] = value
    stream = BytesIO()
    image.save(stream, 'JPEG', exif=exif)
    return stream.getvalue()


def wait_job(client, response, timeout=14400):
    from backend.app.services import jobs
    require(response.status_code == 202, 'Synthetic task was not accepted')
    job_id = response.json()['id']
    started = time.monotonic()
    last_log = started
    while time.monotonic() - started < timeout:
        state = jobs.get(job_id)
        if state['status'] in ('completed', 'failed', 'cancelled', 'interrupted'):
            require(state['status'] == 'completed', f"Synthetic task ended as {state['status']}")
            require(state.get('failed', 0) == 0 and state.get('preview_failed', 0) == 0,
                    'Synthetic task contains failed imports or previews')
            return state
        if time.monotonic() - last_log >= 30:
            print(json.dumps(dict(
                stage='import-progress', processed=state.get('processed', 0),
                previews=state.get('preview_processed', 0),
                elapsed_seconds=round(time.monotonic() - started, 1),
            )), flush=True)
            last_log = time.monotonic()
        time.sleep(.5)
    jobs.cancel(job_id)
    raise TimeoutError('Synthetic task exceeded its time budget; cancellation requested')


def checked_json(response, expected=200):
    require(response.status_code == expected, f'Unexpected local API status {response.status_code}')
    return response.json()


def resource_probe(client, url):
    response = client.get(url)
    require(response.status_code == 200, f'Synthetic resource unavailable: {url}')
    return dict(url=url, sha256=hashlib.sha256(response.content).hexdigest())


def measure_queries(client, count):
    measurements = {}
    queries = {
        'first_page': '/api/photos?page_size=80',
        'deep_page': f'/api/photos?page_size=80&page={math.ceil(count / 80)}',
        'filtered_page': '/api/photos?lens_model=Probe%20lens%201&page_size=80',
        'filename_search': '/api/photos?search=synthetic-000000',
        'statistics': '/api/stats',
        'yearly_report': '/api/reports/yearly?year=2026',
        'monthly_report': '/api/reports/monthly?year=2026&month=9',
    }
    for name, url in queries.items():
        samples = []
        for iteration in range(5):
            started = time.perf_counter()
            value = checked_json(client.get(url))
            samples.append(time.perf_counter() - started)
            if name in ('first_page', 'deep_page'):
                require(value['total'] == count and value['photos'], 'Photo pagination count mismatch')
            elif name == 'filename_search':
                require(value['total'] == 1, 'Filename search did not return exactly one source')
        measurements[name] = dict(
            first_seconds=round(samples[0], 6),
            warm_median_seconds=round(statistics.median(samples[1:]), 6),
            samples_seconds=[round(value, 6) for value in samples],
            response_sha256=hashlib.sha256(
                json.dumps(value, sort_keys=True, ensure_ascii=False).encode('utf-8')
            ).hexdigest(),
        )
    return measurements


def probe(workspace):
    from fastapi.testclient import TestClient
    from backend.app.main import app
    from backend.app.models import engine
    expected = json.loads((workspace / 'expectations.json').read_text('utf-8'))
    with TestClient(app) as client:
        measurements = measure_queries(client, expected['count'])
    engine.dispose()
    report = dict(
        measured_at=datetime.now(timezone.utc).isoformat(), photo_count=expected['count'],
        main_source_sha256=digest(PROJECT / 'backend' / 'app' / 'main.py'),
        query_measurements=measurements,
        scope='Repeated local API measurements on the same generated restored library',
    )
    output = workspace / ('query-probe-' + uuid4().hex + '.json')
    write_json(output, report)
    print(json.dumps(dict(report=str(output), **report), ensure_ascii=False, indent=2), flush=True)


def seed(workspace, count):
    from fastapi.testclient import TestClient
    from PIL import Image
    from backend.app.main import app
    from backend.app.config import save_settings
    from backend.app.models import engine
    from backend.app.services import art_credentials, art_service

    originals = workspace / 'originals'
    originals.mkdir()
    started = time.perf_counter()
    templates = [fixture_bytes(index) for index in range(24)]
    for index in range(count):
        folder = originals / f'batch-{index // 1000:04}'
        folder.mkdir(exist_ok=True)
        (folder / f'synthetic-{index:06}.jpg').write_bytes(
            templates[index % len(templates)] + b'\nSYNTHETIC-RECOVERY-' + index.to_bytes(8, 'big')
        )
    generated_seconds = time.perf_counter() - started
    print(json.dumps(dict(stage='fixtures-created', real_jpeg_files=count)), flush=True)

    def offline_response(**arguments):
        image = arguments['json']['input']['messages'][0]['content'][0]['image']
        return {'output': {'choices': [{'message': {'content': [{'image': image}]}}]}}

    art_service.request_api = offline_response
    if os.name == 'nt':
        art_credentials.save_key(SYNTHETIC_KEY)
    else:
        os.environ['DASHSCOPE_API_KEY'] = SYNTHETIC_KEY
    with TestClient(app) as client:
        started = time.perf_counter()
        imported = wait_job(client, client.post('/api/photos/import', json={
            'paths': [str(originals)], 'recursive': True,
        }))
        import_seconds = time.perf_counter() - started
        require(imported['success'] == count, 'Not all synthetic JPEGs were imported')
        measurements = measure_queries(client, count)
        uploaded_bytes = fixture_bytes(99, (640, 480))
        uploaded = wait_job(client, client.post('/api/photos/upload', files={
            'files': ('browser-upload.jpg', uploaded_bytes, 'image/jpeg'),
        }))
        upload_id = uploaded['photo_ids'][0]
        external = checked_json(client.get('/api/photos?search=synthetic-000000'))['photos'][0]
        checked_json(client.patch(f"/api/photos/{external['id']}", json={
            'favorite': True, 'rating': 4, 'add_tags': ['合成恢复验证'],
        }))
        album = checked_json(client.post('/api/albums', json={
            'name': '合成恢复影集', 'photo_ids': [external['id'], upload_id],
        }))
        edit = checked_json(client.post('/api/editor/edits', data={'payload': json.dumps(dict(
            source_name='browser-upload.jpg', source_hash=hashlib.sha256(uploaded_bytes).hexdigest(),
            photo_id=upload_id, recipe=NEUTRAL,
        ))}, files={'file': ('browser-upload.jpg', uploaded_bytes, 'application/octet-stream')}), 201)
        rendered = BytesIO()
        Image.new('RGB', (96, 64), (30, 90, 170)).save(rendered, 'PNG')
        variant = checked_json(client.post('/api/editor/variants', data={'payload': json.dumps(dict(
            document_id=edit['id'], document_revision=edit['revision'], name='合成编辑副本.png',
        ))}, files={'file': ('render.png', rendered.getvalue(), 'image/png')}), 201)
        generated = wait_job(client, client.post('/api/art/generate', json={
            'cloud_confirmed': True, 'photo_id': upload_id, 'title_confirmed': True,
            'layout': {'title': '合成恢复海报'},
        }))
        work = checked_json(client.get('/api/art/works/' + generated['artwork_id']))
        draft = checked_json(client.post('/api/art/works/' + work['id'] + '/watermark'), 201)
        changed = checked_json(client.put('/api/art/works/' + work['id'], json={
            'revision': work['revision'], 'layout': work['layout'] | {'title': '第二版合成海报'},
        }))
        exported = checked_json(client.post('/api/watermark/drafts/' + draft['id'] + '/export', json={}))
        art_export = checked_json(client.post('/api/art/works/' + work['id'] + '/export', json={'format': 'png'}))
        save_settings({'thumbnail_quality': 83})
        urls = [
            f"/api/photos/{external['id']}/original", external['thumbnail_url'], external['preview_url'],
            f'/api/photos/{upload_id}/original', edit['source_url'], variant['preview_url'],
            work['scene_url'], changed['poster_url'], draft['preview_url'], exported['url'], art_export['url'],
        ]
        rendered_draft = client.post(
            '/api/watermark/drafts/' + draft['id'] + '/render', json=draft['settings_json'],
        )
        require(rendered_draft.status_code == 200, 'Synthetic pinned poster could not render')
        expectation = dict(
            count=count + 1, external_id=external['id'], upload_id=upload_id, album_id=album['id'],
            edit_id=edit['id'], variant_id=variant['id'], artwork_id=work['id'], draft_id=draft['id'],
            resources=[resource_probe(client, url) for url in urls],
            draft_render_sha256=hashlib.sha256(rendered_draft.content).hexdigest(),
        )
        write_json(workspace / 'expectations.json', expectation)
    engine.dispose()
    write_json(workspace / 'performance.json', dict(
        synthetic_jpeg_files=count, dimensions=[96, 64], real_decode_and_previews=True,
        fixture_generation_seconds=round(generated_seconds, 3),
        import_with_previews_seconds=round(import_seconds, 3),
        import_files_per_second=round(count / import_seconds, 3),
        query_measurements=measurements,
        scope='In-process local API, tiny synthetic JPEGs, no RAW, browser rendering, or AI model inference',
    ))


def verify(workspace):
    from fastapi.testclient import TestClient
    from backend.app.main import app
    from backend.app.models import engine
    from backend.app.services import art_credentials
    expected = json.loads((workspace / 'expectations.json').read_text('utf-8'))
    if os.name != 'nt':
        os.environ['DASHSCOPE_API_KEY'] = SYNTHETIC_KEY
    with TestClient(app) as client:
        require(checked_json(client.get('/api/photos'))['total'] == expected['count'], 'Restored total mismatch')
        photo = checked_json(client.get('/api/photos/' + expected['external_id']))
        require(photo['favorite'] and photo['rating'] == 4, 'Photo decisions were not recovered')
        require(checked_json(client.get('/api/albums/' + expected['album_id']))['count'] == 2,
                'Album membership was not recovered')
        for resource in expected['resources']:
            require(resource_probe(client, resource['url']) == resource, 'Recovered resource bytes differ')
        for kind, identifier in [
            ('editor/edits', expected['edit_id']), ('editor/variants', expected['variant_id']),
            ('art/works', expected['artwork_id']), ('watermark/drafts', expected['draft_id']),
        ]:
            checked_json(client.get('/api/' + kind + '/' + identifier))
        draft = checked_json(client.get('/api/watermark/drafts/' + expected['draft_id']))
        require(not draft['source_missing'], 'Pinned poster source was not recovered')
        rendered = client.post('/api/watermark/drafts/' + expected['draft_id'] + '/render',
                               json=draft['settings_json'])
        require(rendered.status_code == 200, 'Recovered watermark could not render')
        require(hashlib.sha256(rendered.content).hexdigest() == expected['draft_render_sha256'],
                'Recovered watermark render differs')
        require(art_credentials.get_key() == SYNTHETIC_KEY, 'Synthetic credential was not recovered')
        require(checked_json(client.get('/api/settings'))['thumbnail_quality'] == 83, 'Settings were not recovered')
    engine.dispose()
    write_json(workspace / 'restored-api.json', dict(
        status='passed', resource_bytes_checked=len(expected['resources']),
        pinned_poster_rerender='passed', credential_scope='same Windows user' if os.name == 'nt' else 'environment',
    ))


def normalize(value, library_roots):
    if isinstance(value, bytes):
        return dict(blob_sha256=hashlib.sha256(value).hexdigest(), bytes=len(value))
    if isinstance(value, dict):
        return {key: normalize(child, library_roots) for key, child in value.items()}
    if isinstance(value, list):
        return [normalize(child, library_roots) for child in value]
    if isinstance(value, str):
        if value.startswith(('{', '[')):
            try:
                return normalize(json.loads(value), library_roots)
            except ValueError:
                pass
        for root in library_roots:
            value = value.replace(str(root), '$LIBRARY').replace(str(root).casefold(), '$LIBRARY')
    return value


def database_manifest(library, library_roots):
    tables = {}
    with closing(sqlite3.connect((library / 'library.db').as_uri() + '?mode=ro', uri=True)) as connection:
        connection.row_factory = sqlite3.Row
        require([tuple(row) for row in connection.execute('PRAGMA integrity_check')] == [('ok',)],
                'Library integrity check failed')
        require(not connection.execute('PRAGMA foreign_key_check').fetchall(), 'Library foreign keys failed')
        for table, schema in connection.execute(
            "SELECT name,sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        ).fetchall():
            quoted = '"' + table.replace('"', '""') + '"'
            columns = connection.execute(f'PRAGMA table_info({quoted})').fetchall()
            order = [column['name'] for column in columns if column['pk']] or [column['name'] for column in columns]
            ordering = ','.join('"' + name.replace('"', '""') + '"' for name in order)
            checksum = hashlib.sha256()
            count = 0
            for row in connection.execute(f'SELECT * FROM {quoted} ORDER BY {ordering}'):
                value = dict(row)
                if table == 'watermark_drafts':
                    value['source_json'] = json.loads(value['source_json'])
                    value['source_json'].setdefault('file_path', None)
                canonical = json.dumps(normalize(value, library_roots), sort_keys=True, ensure_ascii=False)
                checksum.update(canonical.encode('utf-8') + b'\n')
                count += 1
            tables[table] = dict(rows=count, sha256=checksum.hexdigest(), schema=schema)
    return tables


def file_manifest(folder, library_roots=()):
    manifest = {}
    for path in sorted(folder.rglob('*')):
        require(not path.is_symlink() and not getattr(path, 'is_junction', lambda: False)(),
                'Synthetic data unexpectedly contains a link')
        if not path.is_file() or path.name in ('library.db', 'library.db-wal', 'library.db-shm'):
            continue
        relative = path.relative_to(folder)
        if relative.parts[0] == 'export-records' and path.suffix == '.json':
            canonical = json.dumps(normalize(json.loads(path.read_text('utf-8')), library_roots),
                                   sort_keys=True, ensure_ascii=False).encode('utf-8')
            manifest[relative.as_posix()] = hashlib.sha256(canonical).hexdigest()
        else:
            manifest[relative.as_posix()] = digest(path)
    return manifest


def child(phase, workspace, library, count):
    subprocess.run(
        [sys.executable, '-m', 'backend.verify_library_recovery', '--phase', phase,
         '--workspace', str(workspace), '--count', str(count)],
        cwd=PROJECT, env=isolated_environment(library, workspace), check=True,
    )


def run(count, backup_parent, resume_workspace=None):
    ARTIFACTS.mkdir(exist_ok=True)
    if resume_workspace is None:
        workspace = ARTIFACTS / ('library-recovery-' + uuid4().hex)
        workspace.mkdir()
    else:
        workspace = resume_workspace.resolve()
        require(workspace.parent == ARTIFACTS.resolve() and workspace.name.startswith('library-recovery-'),
                'Retry only accepts a generated test workspace')
        require(not any((workspace / name).exists() for name in (
            'offline-source-library', 'offline-originals', 'restored-library', 'recovery.json',
        )), 'Retry only supports failures before the generated source was parked')
        performance = json.loads((workspace / 'performance.json').read_text('utf-8'))
        expectation = json.loads((workspace / 'expectations.json').read_text('utf-8'))
        count = performance['synthetic_jpeg_files']
        require(8 <= count <= 100000 and expectation['count'] == count + 1,
                'Generated seed reports disagree')
        require((workspace / 'source-library' / 'library.db').is_file()
                and (workspace / 'originals').is_dir(), 'Generated source is unavailable')
    source = workspace / 'source-library'
    backup_parent = backup_parent.resolve()
    backup_parent.mkdir(parents=True, exist_ok=True)
    backup_name = workspace.name if resume_workspace is None else workspace.name + '-retry-' + uuid4().hex[:8]
    backup = backup_parent / backup_name
    require(not backup.exists() and not backup.is_relative_to(workspace),
            'Backup destination must be new and outside the generated workspace')
    backup.mkdir()
    restored = workspace / 'restored-library'
    backup_library = backup / 'library'
    roots = (source, backup_library, restored)
    started = time.perf_counter()
    print(json.dumps(dict(workspace=str(workspace), backup=str(backup))), flush=True)
    if resume_workspace is None:
        child('seed', workspace, source, count)
    environment = isolated_environment(workspace / 'maintenance-only', workspace)
    os.environ.clear()
    os.environ.update(environment)
    from backend import migrate_storage
    original_database_hash = digest(source / 'library.db')
    expected_database = database_manifest(source, roots)
    expected_files = file_manifest(source, roots)
    expected_originals = file_manifest(workspace / 'originals')

    interrupted = workspace / 'interrupted-copy'
    copy_checked = migrate_storage.copy_checked
    copy_count = 0

    def fail_copy(original, target):
        nonlocal copy_count
        copy_count += 1
        if copy_count == 2:
            raise OSError('Synthetic interrupted copy')
        return copy_checked(original, target)

    try:
        with patch.object(migrate_storage, 'copy_checked', fail_copy):
            migrate_storage.migrate(source, interrupted)
    except OSError as error:
        require(str(error) == 'Synthetic interrupted copy', 'Unexpected migration failure')
    else:
        raise RuntimeError('Injected interruption was not observed')
    require(not interrupted.exists(), 'Interrupted copy exposed a partial library')
    require(not list(workspace.glob('.photo-library-copy-*')), 'Interrupted staging directory remains')
    occupied = workspace / 'occupied-destination'
    if not occupied.exists():
        occupied.mkdir()
        (occupied / 'keep.txt').write_text('synthetic existing data', 'utf-8')
    require((occupied / 'keep.txt').read_text('utf-8') == 'synthetic existing data',
            'Existing generated occupied-directory fixture changed')
    try:
        migrate_storage.migrate(source, occupied)
    except ValueError:
        pass
    else:
        raise RuntimeError('Occupied destination was accepted')
    require((occupied / 'keep.txt').read_text('utf-8') == 'synthetic existing data',
            'Occupied destination changed')
    print(json.dumps(dict(stage='backup-started', managed_files=len(expected_files))), flush=True)
    backup_started = time.perf_counter()
    migrate_storage.migrate(source, backup_library)
    shutil.copytree(workspace / 'originals', backup / 'external-originals')
    require(database_manifest(backup_library, roots) == expected_database, 'Backup database values differ')
    require(file_manifest(backup_library, roots) == expected_files, 'Backup managed files differ')
    require(file_manifest(backup / 'external-originals') == expected_originals, 'Backup originals differ')
    require(digest(source / 'library.db') == original_database_hash, 'Source database changed during backup')
    backup_seconds = time.perf_counter() - backup_started
    for current, parked in (
        (source, workspace / 'offline-source-library'),
        (workspace / 'originals', workspace / 'offline-originals'),
    ):
        require(current.resolve().is_relative_to(workspace) and parked.resolve().is_relative_to(workspace),
                'Synthetic move escaped the generated workspace')
        require(not parked.exists(), 'Parked synthetic directory already exists')
        current.rename(parked)
    require(not source.exists() and not (workspace / 'originals').exists(), 'Source isolation failed')
    print(json.dumps(dict(stage='restore-started', original_library_available=False)), flush=True)
    restore_started = time.perf_counter()
    migrate_storage.migrate(backup_library, restored)
    shutil.copytree(backup / 'external-originals', workspace / 'originals')
    require(database_manifest(restored, roots) == expected_database, 'Restored database values differ')
    require(file_manifest(restored, roots) == expected_files, 'Restored managed files differ')
    require(file_manifest(workspace / 'originals') == expected_originals, 'Restored original hashes differ')
    child('verify', workspace, restored, count)
    require(digest(workspace / 'offline-source-library' / 'library.db') == original_database_hash,
            'Parked source database changed')
    require(file_manifest(workspace / 'offline-originals') == expected_originals, 'Parked original hashes changed')
    report = dict(
        status='passed', verified_at=datetime.now(timezone.utc).isoformat(),
        seed_reused=resume_workspace is not None,
        workspace=str(workspace), backup=str(backup), synthetic_external_originals=count,
        managed_files_checked=len(expected_files), database_tables_checked=len(expected_database),
        backup_seconds=round(backup_seconds, 3), restore_seconds=round(time.perf_counter() - restore_started, 3),
        total_seconds=round(time.perf_counter() - started, 3),
        source_volume=workspace.anchor, backup_volume=backup.anchor,
        interrupted_copy='passed', occupied_destination='preserved',
        source_original_bytes='unchanged', source_database_bytes='unchanged',
        recovery_source='backup only; generated source library and originals were parked before restore',
        external_original_path_scope='restored to the same absolute path from a separate originals backup',
        database=expected_database,
        environment=dict(python=platform.python_version(), platform=platform.platform(),
                         processor=platform.processor(), sqlite=sqlite3.sqlite_version),
    )
    write_json(workspace / 'recovery.json', report)
    write_json(backup / 'verification.json', report)
    write_json(backup / 'managed-files.sha256.json', expected_files)
    write_json(backup / 'originals.sha256.json', expected_originals)
    for name in ('performance.json', 'expectations.json', 'restored-api.json'):
        shutil.copy2(workspace / name, backup / name)
    for path in workspace.glob('query-probe-*.json'):
        shutil.copy2(path, backup / path.name)
    print(json.dumps({key: value for key, value in report.items() if key != 'database'},
                     ensure_ascii=False, indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--count', type=int, default=24)
    parser.add_argument('--backup-parent', type=Path)
    parser.add_argument('--resume-workspace', type=Path)
    parser.add_argument('--probe-workspace', type=Path)
    parser.add_argument('--phase', choices=('seed', 'verify', 'probe'), help=argparse.SUPPRESS)
    parser.add_argument('--workspace', type=Path, help=argparse.SUPPRESS)
    arguments = parser.parse_args()
    require(8 <= arguments.count <= 100000, 'Synthetic image count must be between 8 and 100000')
    if arguments.phase:
        require(arguments.workspace is not None, 'Internal phase needs its generated workspace')
        workspace = arguments.workspace.resolve()
        require(workspace.parent == ARTIFACTS.resolve() and workspace.name.startswith('library-recovery-'),
                'Internal phase only accepts a generated test workspace')
        require(workspace.is_dir(), 'Generated workspace does not exist')
        library = workspace / ('source-library' if arguments.phase == 'seed' else 'restored-library')
        require(library.resolve().is_relative_to(workspace), 'Generated library escaped its workspace')
        environment = isolated_environment(library, workspace)
        os.environ.clear()
        os.environ.update(environment)
        if arguments.phase == 'seed':
            seed(workspace, arguments.count)
        elif arguments.phase == 'verify':
            verify(workspace)
        else:
            probe(workspace)
    elif arguments.probe_workspace:
        require(arguments.backup_parent is None and arguments.resume_workspace is None,
                'Choose either a recovery drill or an existing query probe')
        workspace = arguments.probe_workspace.resolve()
        require(workspace.parent == ARTIFACTS.resolve() and workspace.name.startswith('library-recovery-'),
                'Query probe only accepts a generated test workspace')
        report = json.loads((workspace / 'recovery.json').read_text('utf-8'))
        require(report['status'] == 'passed' and Path(report['workspace']).resolve() == workspace,
                'Query probe requires a completed generated recovery drill')
        child('probe', workspace, workspace / 'restored-library', arguments.count)
    else:
        require(arguments.backup_parent is not None, 'Choose an explicit backup parent directory')
        run(arguments.count, arguments.backup_parent, arguments.resume_workspace)


if __name__ == '__main__':
    main()
