from pathlib import Path
import sys

import pytest

from desktop import sign_windows


def test_sign_file_uses_sha256_timestamp_and_verifies(monkeypatch,tmp_path):
    certificate=tmp_path/'release.pfx';certificate.write_bytes(b'synthetic pfx')
    target=tmp_path/'PhotoCollection.exe';target.write_bytes(b'synthetic executable')
    tool=tmp_path/'signtool.exe';tool.write_bytes(b'synthetic tool')
    commands=[]
    monkeypatch.setattr(sign_windows,'run',commands.append)
    sign_windows.sign_file(target,tool,certificate,'secret','https://timestamp.example')
    assert commands==[
        [str(tool),'sign','/fd','sha256','/f',str(certificate),'/p','secret','/tr','https://timestamp.example','/td','sha256',str(target)],
        [str(tool),'verify','/pa',str(target)],
    ]


def test_verify_only_does_not_need_a_certificate_or_password(monkeypatch,tmp_path):
    target=tmp_path/'PhotoCollection.exe';target.write_bytes(b'synthetic executable')
    tool=tmp_path/'signtool.exe';tool.write_bytes(b'synthetic tool')
    commands=[]
    monkeypatch.setattr(sign_windows,'find_signtool',lambda explicit:tool)
    monkeypatch.setattr(sign_windows,'run',commands.append)
    monkeypatch.setattr(sys,'argv',['sign_windows.py','--verify-only',str(target)])
    monkeypatch.delenv('PHOTO_SIGNING_CERTIFICATE',raising=False)
    monkeypatch.delenv('PHOTO_SIGNING_PASSWORD',raising=False)
    sign_windows.main()
    assert commands==[[str(tool),'verify','/pa',str(target)]]


def test_explicit_signtool_must_exist(tmp_path):
    with pytest.raises(FileNotFoundError):sign_windows.find_signtool(tmp_path/'missing-signtool.exe')


def test_non_executable_is_rejected_before_signing(monkeypatch,tmp_path):
    certificate=tmp_path/'release.pfx';certificate.write_bytes(b'synthetic pfx')
    target=tmp_path/'README.txt';target.write_text('not an executable')
    monkeypatch.setattr(sign_windows,'run',lambda command:pytest.fail('Must not invoke signtool for a non-executable'))
    with pytest.raises(ValueError,match='requires an existing .exe'):
        sign_windows.sign_file(target,Path('unused-signtool.exe'),certificate,'secret',sign_windows.DEFAULT_TIMESTAMP_URL)


def test_main_requires_the_named_password_variable(monkeypatch,tmp_path,capsys):
    certificate=tmp_path/'release.pfx';certificate.write_bytes(b'synthetic pfx')
    target=tmp_path/'PhotoCollection.exe';target.write_bytes(b'synthetic executable')
    tool=tmp_path/'signtool.exe';tool.write_bytes(b'synthetic tool')
    monkeypatch.setattr(sign_windows,'find_signtool',lambda explicit:tool)
    monkeypatch.setattr(sys,'argv',['sign_windows.py','--certificate',str(certificate),str(target)])
    monkeypatch.delenv('PHOTO_SIGNING_PASSWORD',raising=False)
    with pytest.raises(SystemExit):sign_windows.main()
    assert 'PHOTO_SIGNING_PASSWORD' in capsys.readouterr().err
