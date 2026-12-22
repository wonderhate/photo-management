import sys

import pytest
from desktop.release_audit import audit


@pytest.mark.parametrize('relative',['library-config.json','_internal/library.db','_internal/qwen-art-key.dpapi',
    '.local-notes/private.txt','.env.production','model.safetensors','_internal/model.onnx','logs/session.log','library.db-wal'])
def test_release_rejects_private_files_and_unapproved_weights(tmp_path,relative):
    path=tmp_path/relative;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b'synthetic private fixture')
    with pytest.raises(ValueError):audit(tmp_path,required=False)


def test_release_manifest_detects_content_changes_and_requires_notices(tmp_path):
    (tmp_path/'PhotoCollection.exe').write_bytes(b'synthetic executable')
    first=audit(tmp_path,required=False)
    (tmp_path/'PhotoCollection.exe').write_bytes(b'changed executable')
    assert audit(tmp_path,required=False)!=first
    with pytest.raises(ValueError,match='Missing release resources'):audit(tmp_path)


def test_installer_verification_refuses_existing_install_before_any_mutation(monkeypatch,tmp_path):
    if sys.platform!='win32':pytest.skip('Windows registration guard')
    from desktop import verify_installer
    protected=tmp_path/'existing';protected.mkdir();sentinel=protected/'keep.txt';sentinel.write_text('synthetic registered install')
    monkeypatch.setattr(verify_installer,'registration',lambda:{'InstallLocation':str(protected),'DisplayVersion':'2.5.1'})
    monkeypatch.setattr(sys,'argv',['verify_installer.py',str(tmp_path/'synthetic-installer.exe')])
    monkeypatch.setattr(verify_installer.subprocess,'run',lambda *a,**kw:pytest.fail('Must not launch an installer over an existing installation'))
    with pytest.raises(AssertionError,match='installed copy exists'):verify_installer.main()
    assert sentinel.read_text()=='synthetic registered install'


def test_installer_signature_verification_requires_a_trusted_signature(monkeypatch,tmp_path):
    if sys.platform!='win32':pytest.skip('Windows Authenticode verification')
    from desktop import verify_installer
    target=tmp_path/'PhotoCollection.exe';target.write_bytes(b'synthetic executable')
    calls=[]
    def output(*args,**kwargs):
        calls.append((args,kwargs))
        return '{"Status":"Valid","Subject":"Trusted publisher","Thumbprint":"ABC123"}'
    monkeypatch.setattr(verify_installer.subprocess,'check_output',output)
    verify_installer.require_valid_signature(target)
    assert calls[0][1]['env']['PHOTO_SIGNATURE_TARGET']==str(target)
    monkeypatch.setattr(verify_installer.subprocess,'check_output',lambda *args,**kwargs:'{"Status":"NotSigned","Subject":null,"Thumbprint":null}')
    with pytest.raises(AssertionError,match='NotSigned'):verify_installer.require_valid_signature(target)


def test_previous_installer_hash_mismatch_fails_before_launch(monkeypatch,tmp_path):
    if sys.platform!='win32':pytest.skip('Windows installer verification')
    from desktop import verify_installer
    current=tmp_path/'current.exe';current.write_bytes(b'current synthetic installer')
    previous=tmp_path/'previous.exe';previous.write_bytes(b'previous synthetic installer')
    monkeypatch.setattr(verify_installer,'registration',lambda:None)
    monkeypatch.setattr(sys,'argv',['verify_installer.py',str(current),'--previous-installer',str(previous),
        '--previous-version','2.7.3','--previous-sha256','0'*64])
    monkeypatch.setattr(verify_installer.subprocess,'run',lambda *args,**kwargs:pytest.fail('Must not launch an installer with the wrong hash'))
    with pytest.raises(AssertionError,match='SHA-256 mismatch'):verify_installer.main()
