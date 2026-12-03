from urllib.parse import urlsplit
from desktop.launcher import desktop_url


def test_upgrade_preserves_origin_and_route_but_requests_new_document():
    origin = 'http://127.0.0.1:8000'
    for route in ('/', '/watercolor'):
        old = desktop_url(origin, route, 'old')
        new = desktop_url(origin, route, 'new')
        assert new != old and new != origin + route
        assert urlsplit(new).netloc == '127.0.0.1:8000'
        assert urlsplit(new).path == route
        assert new == desktop_url(origin, route, 'new')


def probe(executable, profile, report):
    """Exercise the source navigation URL with the shipped server and old WebView2 cache."""
    import json
    import subprocess
    import time
    import webview

    health_file = report.with_suffix('.health.json')
    process = subprocess.Popen([executable, '--serve', '--duration', '60', '--status-file', health_file])
    try:
        for _ in range(600):
            if health_file.exists() and health_file.stat().st_size:
                break
            if process.poll() is not None:
                raise RuntimeError('Installed server exited')
            time.sleep(.1)
        health = json.loads(health_file.read_text())
        url = desktop_url(health['url'], '/', health['build_id'])
        window = webview.create_window('Retained profile upgrade regression', url)
        result = {}
        def loaded():
            try:
                for _ in range(200):
                    state = window.evaluate_js("""JSON.stringify({
                        ready: !!document.querySelector('.home-page'),
                        isolated: crossOriginIsolated,
                        worker: typeof Worker === 'function',
                        wasm: typeof WebAssembly === 'object'
                    })""")
                    result.update(json.loads(state))
                    if result['ready']:
                        break
                    time.sleep(.1)
            finally:
                window.destroy()
        window.events.loaded += loaded
        webview.start(gui='edgechromium', private_mode=False, storage_path=str(profile))
        report.write_text(json.dumps(dict(url=url, state=result)))
        if not result or not all(result.values()):
            raise RuntimeError(result)
    finally:
        if process.poll() is None:
            process.terminate()
            process.wait(timeout=15)


if __name__ == '__main__':
    from pathlib import Path
    import sys
    probe(*(Path(arg) for arg in sys.argv[1:]))
