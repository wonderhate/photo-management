"""Lifecycle for isolated, synthetic desktop demo sessions."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
from urllib.request import build_opener, ProxyHandler
from uuid import uuid4

from PIL import Image, ImageDraw

from backend.app.config import PROJECT

SESSION_NAME = re.compile(r'^lumina-demo-([0-9a-f]{32}|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})$')
SAMPLE_NAME = 'lumina-generated-demo.png'


def synthetic_sample(path: Path) -> str:
    """Draw an original illustration; no photo, font, network, or user file is read."""
    image = Image.new('RGB', (1200, 800))
    pixels = image.load()
    top, bottom = (69, 107, 134), (159, 177, 162)
    for y in range(800):
        ratio = y / 799
        color = tuple(round(a + (b - a) * ratio) for a, b in zip(top, bottom))
        for x in range(1200):
            pixels[x, y] = color
    draw = ImageDraw.Draw(image)
    draw.ellipse((822, 152, 958, 288), fill='#ffe3ab')
    draw.polygon([(0, 440), (180, 330), (310, 420), (530, 205), (710, 410), (900, 300), (1200, 450), (1200, 800), (0, 800)], fill='#748e91')
    draw.polygon([(0, 570), (190, 420), (350, 530), (660, 360), (890, 530), (1100, 430), (1200, 495), (1200, 800), (0, 800)], fill='#3f6a71')
    draw.polygon([(0, 645), (240, 570), (430, 630), (620, 520), (850, 595), (1050, 565), (1200, 635), (1200, 800), (0, 800)], fill='#254c58')
    draw.rectangle((0, 702, 1200, 800), fill='#132f3f')
    draw.text((44, 736), 'LUMINA - GENERATED DEMO', fill='#f5f0e6')
    draw.text((44, 766), 'Procedural illustration - Not a photograph', fill='#f5f0e6')
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, format='PNG')
    return hashlib.sha256(path.read_bytes()).hexdigest()


def process_alive(pid: int) -> bool:
    if os.name == 'nt':
        import ctypes
        handle = ctypes.windll.kernel32.OpenProcess(0x00100000, False, pid)
        if not handle:
            return False
        try:
            return ctypes.windll.kernel32.WaitForSingleObject(handle, 0) == 0x102
        finally:
            ctypes.windll.kernel32.CloseHandle(handle)
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except (PermissionError, OSError):
        return True


def remove_session_tree(path: Path) -> None:
    for attempt in range(40):
        try:
            shutil.rmtree(path)
            return
        except FileNotFoundError:
            return
        except PermissionError:
            if attempt == 39:
                raise
            time.sleep(.05)


class DemoSessionManager:
    def __init__(self, root: Path | None = None, startup_timeout: float = 45):
        self._root = root
        self.startup_timeout = startup_timeout
        self.records: dict[str, dict] = {}
        self.lock = threading.RLock()

    @property
    def root(self) -> Path:
        value = self._root or Path(os.environ.get('PHOTO_DEMO_TEMP_ROOT', tempfile.gettempdir()))
        return value.expanduser().resolve()

    def session_path(self, session_id: str) -> Path:
        if not re.fullmatch(r'[0-9a-f]{32}', session_id):
            raise ValueError('Invalid demo session id')
        path = self.root / f'lumina-demo-{session_id}'
        if path.parent != self.root:
            raise ValueError('Invalid demo session path')
        return path

    def cleanup_orphans(self) -> None:
        root = self.root
        root.mkdir(parents=True, exist_ok=True)
        for path in root.iterdir():
            match = SESSION_NAME.fullmatch(path.name)
            if not match or path.is_symlink() or not path.is_dir():
                continue
            owner = path / 'owner.json'
            try:
                pid = int(json.loads(owner.read_text(encoding='utf-8'))['pid'])
            except (OSError, ValueError, KeyError, TypeError):
                pid = 0
            if not pid or not process_alive(pid):
                remove_session_tree(path)

    def create(self) -> dict:
        self.cleanup_orphans()
        session_id = uuid4().hex
        path = self.session_path(session_id)
        path.mkdir(parents=False, exist_ok=False)
        process = None
        managed_pid = None
        log = None
        try:
            digest = synthetic_sample(path / 'assets' / SAMPLE_NAME)
            for name in ('data', 'models', 'exports', 'state'):
                (path / name).mkdir()
            status = path / 'status.json'
            log = (path / 'launcher.log').open('wb')
            with socket.socket() as listener:
                listener.bind(('127.0.0.1', 0))
                port = listener.getsockname()[1]
            arguments = [sys.executable]
            if not getattr(sys, 'frozen', False):
                arguments += ['-m', 'desktop.launcher']
            arguments += ['--serve', '--port', str(port), '--status-file', str(status)]
            env = os.environ.copy()
            for key in ('DASHSCOPE_API_KEY', 'QWEN_API_KEY', 'OPENAI_API_KEY'):
                env.pop(key, None)
            env.update(
                PHOTO_DATA_DIR=str(path / 'data'),
                PHOTO_LIBRARY_CONFIG=str(path / 'demo-config.json'),
                PHOTO_MODELS_DIR=str(path / 'models'),
                PHOTO_EXPORT_DIR=str(path / 'exports'),
                PHOTO_DEMO_TEMP_ROOT=str(path / 'nested-temp'),
                PHOTO_DEMO_MODE='1',
                PHOTO_AUTOLOAD_AI='0',
                LOCALAPPDATA=str(path / 'state'),
                XDG_STATE_HOME=str(path / 'state'),
            )
            process = subprocess.Popen(
                arguments, cwd=PROJECT, env=env, stdout=log, stderr=subprocess.STDOUT,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0,
            )
            (path / 'owner.json').write_text(json.dumps({'pid': process.pid, 'session_id': session_id}), encoding='utf-8')
            deadline = time.monotonic() + self.startup_timeout
            opener = build_opener(ProxyHandler({}))
            last_error = None
            while time.monotonic() < deadline:
                if process.poll() is not None:
                    raise RuntimeError('Demo backend exited before becoming ready')
                if status.is_file():
                    try:
                        value = json.loads(status.read_text(encoding='utf-8'))
                        if isinstance(value.get('pid'), int):
                            managed_pid = value['pid']
                            with opener.open(value['url'] + '/api/health', timeout=2) as response:
                                health = json.load(response)
                                child_session = response.headers['X-PhotoCollection-Session']
                                child_library = response.headers['X-PhotoCollection-Library']
                            if Path(health['data_dir']).resolve() != (path / 'data').resolve():
                                raise RuntimeError('Demo backend escaped its temporary library')
                            record = {
                                'process': process, 'managed_pid': managed_pid, 'log': log, 'path': path, 'api_base': value['url'],
                                'child_session': child_session, 'child_library': child_library,
                            }
                            (path / 'owner.json').write_text(json.dumps({'pid': managed_pid, 'session_id': session_id}), encoding='utf-8')
                            with self.lock:
                                self.records[session_id] = record
                            return {
                                'schema_version': 1,
                                'session_id': session_id,
                                'synthetic_assets': [{
                                    'name': SAMPLE_NAME,
                                    'sha256': digest,
                                    'illustration': True,
                                    'url': f'/api/demo/sessions/{session_id}/assets/{SAMPLE_NAME}',
                                }],
                                'steps': ['adjust', 'watermark', 'export'],
                                'exports': {'mode': 'download', 'directory': 'exports'},
                                'dispose': {'method': 'DELETE', 'url': f'/api/demo/sessions/{session_id}'},
                                'proxy_base': f'/api/demo/proxy/{session_id}',
                            }
                    except (ValueError, KeyError, OSError, json.JSONDecodeError) as error:
                        last_error = error
                time.sleep(.1)
            raise TimeoutError('Demo backend did not start in time') from last_error
        except Exception:
            if process is not None:
                self.stop_process(process, managed_pid)
            if log is not None:
                log.close()
            remove_session_tree(path)
            raise

    @staticmethod
    def stop_process(process: subprocess.Popen, managed_pid: int | None = None) -> None:
        if managed_pid and managed_pid != process.pid:
            try:
                os.kill(managed_pid, signal.SIGTERM)
            except (ProcessLookupError, PermissionError, OSError):
                pass
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
        if managed_pid:
            deadline = time.monotonic() + 10
            while process_alive(managed_pid) and time.monotonic() < deadline:
                time.sleep(.05)
            if process_alive(managed_pid):
                try:
                    os.kill(managed_pid, getattr(signal, 'SIGKILL', signal.SIGTERM))
                except (ProcessLookupError, PermissionError, OSError):
                    pass

    def get(self, session_id: str) -> dict:
        with self.lock:
            record = self.records.get(session_id)
        if record is None:
            raise KeyError(session_id)
        return record

    def dispose(self, session_id: str) -> None:
        self.session_path(session_id)
        with self.lock:
            record = self.records.pop(session_id, None)
        if record is None:
            return
        try:
            self.stop_process(record['process'], record['managed_pid'])
        finally:
            record['log'].close()
            path = record['path']
            if path.parent == self.root and SESSION_NAME.fullmatch(path.name):
                remove_session_tree(path)

    def dispose_all(self) -> None:
        with self.lock:
            ids = list(self.records)
        for session_id in ids:
            self.dispose(session_id)


sessions = DemoSessionManager()
