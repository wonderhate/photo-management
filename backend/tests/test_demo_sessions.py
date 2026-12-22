import hashlib
from pathlib import Path

from backend.app.config import DATA


def snapshot(root: Path) -> dict[str, str]:
    return {
        path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in root.rglob('*') if path.is_file()
    }


def test_demo_session_isolated_contract_cleanup_and_old_library_preservation(client, monkeypatch, tmp_path):
    temporary_root = tmp_path / 'os-temporary'
    stale = temporary_root / 'lumina-demo-00000000-0000-0000-0000-000000000000'
    stale.mkdir(parents=True)
    (stale / 'stale.txt').write_text('synthetic orphan', encoding='utf-8')
    unrelated = temporary_root / 'keep-me'
    unrelated.mkdir()
    (unrelated / 'sentinel.txt').write_text('not a demo', encoding='utf-8')
    monkeypatch.setenv('PHOTO_DEMO_TEMP_ROOT', str(temporary_root))
    before = snapshot(DATA)

    response = client.post('/api/demo/sessions')
    assert response.status_code == 201, response.text
    value = response.json()
    assert value['schema_version'] == 1
    assert value['steps'] == ['adjust', 'watermark', 'export']
    assert value['exports'] == {'mode': 'download', 'directory': 'exports'}
    assert value['dispose'] == {'method': 'DELETE', 'url': f"/api/demo/sessions/{value['session_id']}"}
    session_root = temporary_root / f"lumina-demo-{value['session_id']}"
    assert (session_root / 'data' / 'library.db').is_file()
    assert not stale.exists()
    assert (unrelated / 'sentinel.txt').read_text(encoding='utf-8') == 'not a demo'

    assert len(value['synthetic_assets']) == 1
    asset = value['synthetic_assets'][0]
    assert asset['illustration'] is True
    content = client.get(asset['url'])
    assert content.status_code == 200
    assert content.content.startswith(b'\x89PNG\r\n\x1a\n')
    assert hashlib.sha256(content.content).hexdigest() == asset['sha256']

    health = client.get(f"/api/demo/proxy/{value['session_id']}/health")
    assert health.status_code == 200, health.text
    assert Path(health.json()['data_dir']) == session_root / 'data'
    assert Path(health.json()['data_dir']) != DATA
    exported = client.post(
        f"/api/demo/proxy/{value['session_id']}/demo-session/exports",
        data={'width': '1200', 'height': '800', 'format': 'png'},
        files={'file': ('demo.png', content.content, 'image/png')},
    )
    assert exported.status_code == 201, exported.text
    result = exported.json()
    export_name = result['url'].rsplit('/', 1)[-1]
    export_path = session_root / 'exports' / export_name
    assert export_path.is_file()
    assert export_path.read_bytes() == content.content
    assert client.get(f"/api/demo/proxy/{value['session_id']}{result['url'][4:]}").content == content.content
    assert client.post(f"/api/demo/proxy/{value['session_id']}/art/generate", json={}).status_code == 403
    assert snapshot(DATA) == before

    assert client.delete(value['dispose']['url']).status_code == 204
    assert client.delete(value['dispose']['url']).status_code == 204
    assert not session_root.exists()
    assert snapshot(DATA) == before
