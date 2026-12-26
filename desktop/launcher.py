"""Local desktop server and native window.

Windows uses WebView2 (pywebview gui='edgechromium'); macOS uses WKWebView ('cocoa');
Linux uses QtWebEngine ('qt'). The backend and UI are identical on every platform.
"""
import argparse
import json
import logging
import multiprocessing
import os
from pathlib import Path
import socket
import sys
import threading
import time
import urllib.request
from uuid import uuid4


def follow_browser_fullscreen(window) -> None:
    if os.name != 'nt':
        return  # ponytail: only WebView2 reports ContainsFullScreenElement; Qt/GTK fullscreen is handled in-app
    from System import Action
    native = window.native
    def bind() -> None:
        if getattr(native, '_photo_fullscreen_bound', False): return
        core = native.webview.CoreWebView2
        def changed(sender, event) -> None:
            if bool(core.ContainsFullScreenElement) != native.is_fullscreen:
                native.toggle_fullscreen()
        core.ContainsFullScreenElementChanged += changed
        native._photo_fullscreen_bound = True
        native._photo_fullscreen_handler = changed
    native.Invoke(Action(bind))



LIGHT_THEME_REGISTRY_PATH = r'Software\Microsoft\Windows\CurrentVersion\Themes\Personalize'
DWMWA_USE_IMMERSIVE_DARK_MODE = 20
LIGHT_BACKGROUND = '#f6f4ee'
DARK_BACKGROUND = '#0c0d0e'

def prefers_light_theme() -> bool:
    if os.name != 'nt': return True
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, LIGHT_THEME_REGISTRY_PATH) as key:
            return bool(winreg.QueryValueEx(key, 'AppsUseLightTheme')[0])
    except (OSError, ImportError):
        return True


SWP_FRAMECHANGED_FLAGS = 0x0027  # SWP_NOSIZE | SWP_NOMOVE | SWP_NOZORDER | SWP_FRAMECHANGED


def apply_window_theme(window, light: bool) -> None:
    if os.name != 'nt': return
    try:
        import ctypes
        hwnd = getattr(window.native, 'hwnd', None) or getattr(window.native, '_hwnd', None)
        if not hwnd and hasattr(window.native, 'Handle'):
            hwnd = ctypes.c_void_p(window.native.Handle.ToInt64())
        if not hwnd: return
        value = ctypes.c_int(0 if light else 1)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE, ctypes.byref(value), ctypes.sizeof(value))
        ctypes.windll.user32.SetWindowPos(hwnd, 0, 0, 0, 0, 0, SWP_FRAMECHANGED_FLAGS)
    except (AttributeError, OSError):
        pass  # WebView2 backend versions expose HWND differently; page theme remains authoritative.


def apply_webview_color_scheme(window, theme: str | None) -> None:
    """Pin prefers-color-scheme only for an explicit app theme; Auto keeps following Windows."""
    if os.name != 'nt': return
    try:
        from System import Action
        from Microsoft.Web.WebView2.Core import CoreWebView2PreferredColorScheme
        def set_scheme() -> None:
            try:
                core = window.native.webview.CoreWebView2
                profile = getattr(core, 'Profile', None)
                if profile is None:
                    logging.warning('WebView2 CoreWebView2.Profile is None')
                    return
                profile.PreferredColorScheme = getattr(CoreWebView2PreferredColorScheme, (theme or 'auto').title())
            except Exception:
                logging.exception('Failed to set WebView2 PreferredColorScheme')
        window.native.Invoke(Action(set_scheme))
    except Exception:
        logging.exception('Failed to invoke WebView2 PreferredColorScheme update')


def bind_system_theme_reapply(window, state: dict) -> None:
    """pywebview repaints the title bar with the Windows theme; restore the page theme afterwards."""
    if os.name != 'nt': return
    try:
        from System import Action
        from Microsoft.Win32 import SystemEvents
        native = window.native
        def bind() -> None:
            if getattr(native, '_photo_theme_bound', False): return
            def reapply() -> None:
                apply_window_theme(window, state['light'])
            def changed(sender, event) -> None:
                try:
                    native.BeginInvoke(Action(reapply))  # Queued behind pywebview's own handler.
                except Exception:
                    pass  # The form is closing.
            SystemEvents.UserPreferenceChanged += changed
            native._photo_theme_bound = True
            native._photo_theme_handler = changed
        native.Invoke(Action(bind))
    except Exception:
        logging.exception('Failed to watch Windows theme changes')


def bind_restore_repaint(window) -> None:
    """Force WebView2 WinForms control to re-composite after Windows minimize/restore."""
    if os.name != 'nt': return
    try:
        from System import Action
        import System.Windows.Forms as WinForms
        native = window.native
        def bind() -> None:
            if getattr(native, '_photo_restore_bound', False): return
            was_minimized = [native.WindowState == WinForms.FormWindowState.Minimized]
            def on_resize(sender, event) -> None:
                minimized = native.WindowState == WinForms.FormWindowState.Minimized
                if was_minimized[0] and not minimized:
                    try:
                        wv = native.webview
                        wv.Visible = False
                        wv.Visible = True
                        wv.PerformLayout()
                        wv.Invalidate()
                        wv.Update()
                    except Exception:
                        pass
                was_minimized[0] = minimized
            native.Resize += on_resize
            native._photo_restore_bound = True
            native._photo_restore_handler = on_resize
        native.Invoke(Action(bind))
    except Exception:
        pass


def apply_window_background(window, light: bool) -> None:
    window.background_color = window_background(light)
    if os.name != 'nt': return
    try:
        from System import Action
        from System.Drawing import ColorTranslator
        def paint() -> None:
            try:
                color = ColorTranslator.FromHtml(window.background_color)
                window.native.BackColor = color
                window.native.webview.DefaultBackgroundColor = color
            except Exception:
                pass
        window.native.Invoke(Action(paint))
    except Exception:
        pass


def page_stored_theme(window) -> str | None:
    """The theme the user picked in the app, or None while it follows the system."""
    try:
        value = window.evaluate_js("localStorage.getItem('theme')")
    except Exception:
        return None
    return value if value in ('light', 'dark') else None


def page_prefers_light_theme(window, fallback: bool) -> bool:
    """Read the same remembered/system theme that the page applies before React mounts."""
    try:
        value = window.evaluate_js("""(() => {
            const stored = localStorage.getItem('theme');
            return stored === 'light' || (stored !== 'dark' && matchMedia('(prefers-color-scheme: light)').matches);
        })()""")
        if isinstance(value, bool): return value
    except Exception:
        pass
    return fallback


def apply_page_theme(window, state: dict, light: bool, explicit: bool) -> None:
    state['light'] = light
    apply_webview_color_scheme(window, ('light' if light else 'dark') if explicit else None)
    apply_window_theme(window, light)
    apply_window_background(window, light)


THEME_OBSERVER_JS = """(() => {
    if (window.__pcThemeObserverInstalled) return;
    window.__pcThemeObserverInstalled = true;
    const sync = () => {
        const theme = document.documentElement.dataset.theme;
        if (theme === 'light' || theme === 'dark') {
            const stored = localStorage.getItem('theme');
            window.pywebview?.api?.sync_window_theme?.(theme === 'light', stored === 'light' || stored === 'dark');
        }
    };
    new MutationObserver(sync).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    sync();
})()"""


def window_background(light: bool) -> str:
    return LIGHT_BACKGROUND if light else DARK_BACKGROUND


def desktop_url(origin: str, path: str, build_id: str) -> str:
    # Keep the origin (and its local storage) while making the first document
    # request after an upgrade miss the previous build's navigation cache.
    from urllib.parse import urlencode
    return origin + path + '?' + urlencode({'pc_build': build_id})


def state_dir() -> Path:
    """Mirrors backend.app.config.state_root() so logging works before the app imports."""
    if os.name == 'nt':
        base = os.environ.get('LOCALAPPDATA') or Path.home()
    elif sys.platform == 'darwin':
        base = Path.home() / 'Library' / 'Application Support'
    else:
        base = os.environ.get('XDG_STATE_HOME') or Path.home() / '.local' / 'state'
    return Path(base) / 'PhotoCollection'


def gui_backend() -> str:
    if os.name == 'nt': return 'edgechromium'
    if sys.platform == 'darwin': return 'cocoa'
    return 'qt'


def report_fatal(error: Exception) -> None:
    if os.name == 'nt':
        import ctypes
        ctypes.windll.user32.MessageBoxW(0, str(error), '光影集启动失败', 0x10)


def restart_arguments(args, port):
    result=[sys.executable] if getattr(sys,'frozen',False) else [sys.executable,'-m','desktop.launcher']
    result+=['--port',str(port)]
    if args.serve:result.append('--serve')
    if args.duration:result+=['--duration',str(args.duration)]
    if args.status_file:result+=['--status-file',str(args.status_file.resolve())]
    if args.window_check:result.append('--window-check')
    if args.window_check_path!='/':result+=['--window-check-path',args.window_check_path]
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--serve', action='store_true', help='Run without a window for diagnostics')
    parser.add_argument('--port', type=int, default=0)
    parser.add_argument('--duration', type=float, default=0)
    parser.add_argument('--status-file', type=Path)
    parser.add_argument('--window-check', action='store_true', help='Verify native WebView startup, then close')
    parser.add_argument('--window-check-path', choices=['/','/watercolor','/watermark/gallery','/tools/analyze','/tools/raw','/tools/edit'], default='/')
    parser.add_argument('--dialog', choices=['files','videos','directory','catalog','lut-directory'])
    parser.add_argument('--result', type=Path)
    args = parser.parse_args()
    if args.dialog:
        from backend.app.dialog import select_paths
        if not args.result: parser.error('--dialog requires --result')
        args.result.write_text(json.dumps(select_paths(args.dialog)), 'utf-8')
        return
    log_dir = state_dir() / 'logs'
    log_dir.mkdir(parents=True, exist_ok=True)
    # Windowed Windows executables have no stdout; uvicorn logging requires a stream.
    stream = (log_dir / 'desktop.log').open('a', encoding='utf-8', buffering=1)
    sys.stdout = sys.stderr = stream
    logging.basicConfig(stream=stream, level=logging.INFO)
    from backend.app.main import app
    import uvicorn
    sock = socket.socket()
    # POSIX keeps recently closed loopback connections in TIME_WAIT across exec.
    # This permits rebinding that port after shutdown, without SO_REUSEPORT.
    if os.name != 'nt':sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        sock.bind(('127.0.0.1', args.port or 8000))
    except OSError:
        if args.port: raise
        sock.bind(('127.0.0.1', 0))
    sock.listen(128)
    url = f'http://127.0.0.1:{sock.getsockname()[1]}'
    # The desktop API serves HTTP only. Auto-detection can import remnants of
    # an older frozen WebSocket dependency after an in-place upgrade.
    server = uvicorn.Server(uvicorn.Config(app, host='127.0.0.1', log_level='info', proxy_headers=False, ws='none'))
    worker = threading.Thread(target=server.run, kwargs={'sockets': [sock]}, daemon=True)
    from backend.app import runtime_control
    restart_requested=threading.Event();window=None;run_id=str(uuid4())
    def restart():
        restart_requested.set()
        if window is not None:window.destroy()
        else:server.should_exit=True
    runtime_control.install(restart)
    worker.start()
    try:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            if not worker.is_alive(): raise RuntimeError(f'启动失败，请查看 {log_dir}')
            try:
                with opener.open(url + '/api/health', timeout=2) as response:
                    health = json.load(response)
                break
            except (OSError, ValueError): time.sleep(.2)
        else: raise TimeoutError('本地服务未能及时启动')
        if args.status_file:
            args.status_file.write_text(json.dumps({'url': url, **health,'pid':os.getpid(),'run_id':run_id}), 'utf-8')
        if args.serve:
            worker.join(args.duration or None)
        else:
            import webview
            from desktop.icon import application_icon
            webview.settings['ALLOW_DOWNLOADS'] = True
            initial_light = prefers_light_theme()
            window=webview.create_window('光影集 · 摄影管理', desktop_url(url, args.window_check_path if args.window_check else '/', health['build_id']), width=1440, height=960, min_size=(900, 650), background_color=window_background(initial_light))
            theme_state = {'light': initial_light}
            def sync_window_theme(light: bool, explicit: bool = False) -> None:
                apply_page_theme(window, theme_state, bool(light), bool(explicit))
            window.expose(sync_window_theme)
            first_paint = threading.Event()
            if os.name == 'nt':
                # Keep WebView2 painting while the page resolves its stored theme.
                def before_show():
                    window.native.Opacity = 0
                window.events.before_show += before_show
            window_check_result={}
            def shown() -> None:
                if os.name == 'nt':
                    from System import Action
                    apply_window_theme(window, initial_light)
                    first_paint.wait(5)  # Reveal even if navigation fails.
                    if window.events.closed.is_set(): return
                    def reveal():
                        try:
                            from System.Drawing import ColorTranslator
                            color = ColorTranslator.FromHtml(window.background_color)
                            window.native.BackColor = color
                            window.native.webview.DefaultBackgroundColor = color
                        finally:
                            window.native.Opacity = 1
                    window.native.Invoke(Action(reveal))
                    from desktop.native_file_drag import NativeFileDrag
                    from backend.app.services.file_actions import install_native_drag
                    install_native_drag(NativeFileDrag(window.native))
            window.events.shown += shown
            def loaded() -> None:
                stored = page_stored_theme(window)
                light = page_prefers_light_theme(window, initial_light)
                apply_page_theme(window, theme_state, light, stored is not None)
                bind_system_theme_reapply(window, theme_state)
                try:
                    window.evaluate_js(THEME_OBSERVER_JS)
                except Exception:
                    pass
                if os.name == 'nt' and not first_paint.is_set():
                    window.evaluate_js("""new Promise(resolve => {
                        const observer = new PerformanceObserver(entries => {
                            if (entries.getEntriesByName('first-contentful-paint').length) {
                                observer.disconnect();
                                resolve(true);
                            }
                        });
                        observer.observe({type:'paint', buffered:true});
                    })""", lambda _: first_paint.set())
                follow_browser_fullscreen(window)
                bind_restore_repaint(window)
                if args.window_check:
                    # A WebView load event can also mean a blank React shell or
                    # failed module import. Wait for the actual app and report
                    # supported browser primitives without opening any photos.
                    deadline=time.monotonic()+float(os.environ.get('PHOTO_WINDOW_CHECK_TIMEOUT','40'))
                    start_dismissed=False
                    while time.monotonic()<deadline:
                        state=window.evaluate_js("""JSON.stringify({
                            start_ready:!!document.querySelector('.desktop-start-card'),
                            app_ready:!!document.querySelector('.app-shell .topbar'),
                            home_ready:!!document.querySelector('.home-page'),
                            watercolor_ready:!!document.querySelector('.art-page'),
                            isolated:crossOriginIsolated,
                            wasm:typeof WebAssembly==='object',
                            worker:typeof Worker==='function',
                            path:location.pathname
                        })""")
                        state=json.loads(state) if isinstance(state,str) else state
                        if state and state.get('start_ready') and not state.get('app_ready') and not start_dismissed:
                            window_check_result['start_screen_seen']=True
                            start_dismissed=True
                            window.evaluate_js("document.querySelector('.desktop-start-choices button:last-child')?.click()")
                            time.sleep(.1);continue
                        if state and state.get('app_ready'):
                            if args.window_check_path=='/' and not state.get('home_ready'):time.sleep(.1);continue
                            if args.window_check_path=='/watercolor' and not state.get('watercolor_ready'):time.sleep(.1);continue
                            window_check_result.update(state)
                            break
                        time.sleep(.1)
                    window_check_result['window_loaded']=bool(window_check_result.get('app_ready'))
                    if args.status_file: args.status_file.write_text(json.dumps({'url':url, **health, **window_check_result}), 'utf-8')
                    first_paint.set()
                    window.destroy()
            window.events.loaded += loaded
            webview.start(gui=gui_backend(), private_mode=False, storage_path=str(log_dir.parent / 'webview'), icon=str(application_icon(log_dir.parent)))
            if args.window_check and not all(window_check_result.get(key) for key in ('window_loaded','isolated','wasm','worker')):
                raise RuntimeError('Native window did not render the application with the required local runtime capabilities')
    finally:
        from backend.app.services.file_actions import install_native_drag
        install_native_drag(None)
        server.should_exit = True
        worker.join(timeout=15)
        sock.close()
        stream.flush()
        runtime_control.install(None)
    if restart_requested.is_set():
        if worker.is_alive():raise RuntimeError('旧服务尚未结束，未启动另一图库；请等待后重新打开程序')
        from backend.app.models import engine
        engine.dispose()
        arguments=restart_arguments(args,int(url.rsplit(':',1)[1]))
        if not getattr(sys,'frozen',False):os.chdir(Path(__file__).resolve().parents[1])
        os.execv(sys.executable,arguments)


if __name__ == '__main__':
    multiprocessing.freeze_support()
    try:
        main()
    except Exception as error:
        logging.exception('Desktop application failed')
        if '--serve' not in sys.argv and '--dialog' not in sys.argv and '--window-check' not in sys.argv:
            report_fatal(error)
        raise
