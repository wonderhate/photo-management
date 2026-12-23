"""Behaviour of the desktop theme glue: the injected scripts really run (in Node), WinForms is faked."""
import ctypes
import json
import shutil
import subprocess
import sys
from types import ModuleType, SimpleNamespace

import pytest

from desktop import launcher

# Minimal browser surface for the two injected scripts.
PAGE = """
const env = JSON.parse(process.argv[1]);
const store = {...env.store};
globalThis.localStorage = {getItem: k => k in store ? store[k] : null, setItem: (k, v) => { store[k] = v; }};
globalThis.matchMedia = () => ({matches: env.systemLight});
const observers = [], calls = [], dataset = {...env.dataset};
globalThis.document = {documentElement: {dataset}};
globalThis.window = {pywebview: {api: {sync_window_theme: (...args) => calls.push(args)}}};
globalThis.MutationObserver = class {
    constructor(callback) { this.callback = callback; }
    observe(target, options) { observers.push({callback: this.callback, options}); }
};
const setTheme = value => { dataset.theme = value; observers.forEach(o => o.callback()); };
"""


def node(body, **env):
    if not shutil.which('node'):
        pytest.skip('Node.js is required to execute the injected scripts')
    env = {'store': {}, 'systemLight': False, 'dataset': {}, **env}
    done = subprocess.run(['node', '-e', PAGE + body, json.dumps(env)], capture_output=True, text=True, check=True, timeout=30)
    return json.loads(done.stdout)


class Page:
    def __init__(self, **env):
        self.env = env

    def evaluate_js(self, script):
        return node(f'const value = eval({json.dumps(script)}); console.log(JSON.stringify({{value, dataset}}));', **self.env)['value']


@pytest.mark.parametrize('store,system_light,expected', [
    ({'theme': 'light'}, False, True),
    ({'theme': 'dark'}, True, False),
    ({}, False, False),
    ({}, True, True),
    ({'theme': 'sepia'}, False, False),
])
def test_page_theme_prefers_stored_choice_then_media_query(store, system_light, expected):
    # The Python fallback is deliberately the opposite: a readable page always wins over it.
    assert launcher.page_prefers_light_theme(Page(store=store, systemLight=system_light), not expected) is expected


@pytest.mark.parametrize('fallback', [True, False])
def test_unreadable_page_uses_fallback_and_has_no_stored_theme(fallback):
    class Broken:
        def evaluate_js(self, script):
            raise RuntimeError('navigation')
    assert launcher.page_prefers_light_theme(Broken(), fallback) is fallback
    assert launcher.page_stored_theme(Broken()) is None


def test_only_light_or_dark_count_as_a_stored_theme():
    assert launcher.page_stored_theme(Page(store={'theme': 'dark'})) == 'dark'
    assert launcher.page_stored_theme(Page(store={'theme': 'sepia'})) is None
    assert launcher.page_stored_theme(Page()) is None


def test_reading_the_theme_never_rewrites_the_page():
    seen = []
    class Spy:
        def evaluate_js(self, script):
            seen.append(script)
            return None
    launcher.page_stored_theme(Spy())
    launcher.page_prefers_light_theme(Spy(), True)
    assert not any('dataset' in script for script in seen)


def test_observer_reports_changes_with_their_source_and_installs_once():
    script = json.dumps(launcher.THEME_OBSERVER_JS)
    calls = node(f"""eval({script}); eval({script});
        setTheme('light');                                  // system change: nothing stored
        localStorage.setItem('theme', 'dark'); setTheme('dark');  // user choice
        setTheme('sepia');
        console.log(JSON.stringify({{calls, observers: observers.map(o => o.options)}}));""", dataset={'theme': 'dark'})
    assert calls['observers'] == [{'attributes': True, 'attributeFilter': ['data-theme']}]
    assert calls['calls'] == [[False, False], [True, False], [False, True]]


class Event:
    def __init__(self):
        self.handlers = []

    def __iadd__(self, handler):
        self.handlers.append(handler)
        return self

    def fire(self):
        for handler in list(self.handlers):
            handler(None, None)


@pytest.fixture
def winforms(monkeypatch):
    """Fake the .NET and Win32 surface so the Windows branches run on any platform."""
    def module(name, **attributes):
        result = ModuleType(name)
        result.__dict__.update(attributes)
        monkeypatch.setitem(sys.modules, name, result)
        return result

    scheme = SimpleNamespace(Auto='auto', Light='light', Dark='dark')
    events = SimpleNamespace(UserPreferenceChanged=Event())
    state = SimpleNamespace(Minimized='min', Normal='normal', Maximized='max')
    forms = module('System.Windows.Forms', FormWindowState=state)
    windows = module('System.Windows', Forms=forms)
    drawing = module('System.Drawing', ColorTranslator=SimpleNamespace(FromHtml=lambda value: value))
    module('System', Action=lambda f: f, Windows=windows, Drawing=drawing)
    core = module('Microsoft.Web.WebView2.Core', CoreWebView2PreferredColorScheme=scheme)
    webview2 = module('Microsoft.Web.WebView2', Core=core)
    web = module('Microsoft.Web', WebView2=webview2)
    win32 = module('Microsoft.Win32', SystemEvents=events)
    module('Microsoft', Web=web, Win32=win32)

    dark_title = []
    dwm = SimpleNamespace(DwmSetWindowAttribute=lambda hwnd, attr, value, size: dark_title.append(value._obj.value))
    user32 = SimpleNamespace(SetWindowPos=lambda *args: None)
    monkeypatch.setattr(ctypes, 'windll', SimpleNamespace(dwmapi=dwm, user32=user32), raising=False)
    monkeypatch.setattr(launcher, 'os', SimpleNamespace(name='nt'))

    class Control:
        Visible = True
        repaints = 0
        CoreWebView2 = SimpleNamespace(Profile=SimpleNamespace(PreferredColorScheme=None))
        def PerformLayout(self): pass
        def Invalidate(self): pass
        def Update(self): self.repaints += 1

    class Form:
        hwnd = 1
        WindowState = 'normal'
        def __init__(self):
            self.webview = Control()
            self.Resize = Event()
        def Invoke(self, action): action()
        BeginInvoke = Invoke

    window = SimpleNamespace(native=Form(), background_color=None)
    return SimpleNamespace(window=window, events=events, dark_title=dark_title,
                           profile=window.native.webview.CoreWebView2.Profile)


@pytest.mark.parametrize('light,explicit,scheme', [
    (True, False, 'auto'), (False, False, 'auto'), (True, True, 'light'), (False, True, 'dark'),
])
def test_only_an_explicit_theme_pins_the_webview_scheme(winforms, light, explicit, scheme):
    state = {}
    launcher.apply_page_theme(winforms.window, state, light, explicit)
    assert winforms.profile.PreferredColorScheme == scheme
    assert winforms.dark_title == [0 if light else 1]
    assert winforms.window.native.BackColor == launcher.window_background(light)
    assert winforms.window.native.webview.DefaultBackgroundColor == launcher.window_background(light)
    assert state == {'light': light}


def test_windows_theme_change_restores_the_page_title_bar(winforms):
    state = {'light': False}
    launcher.bind_system_theme_reapply(winforms.window, state)
    launcher.bind_system_theme_reapply(winforms.window, state)
    assert len(winforms.events.UserPreferenceChanged.handlers) == 1
    winforms.events.UserPreferenceChanged.fire()
    state['light'] = True
    winforms.events.UserPreferenceChanged.fire()
    assert winforms.dark_title == [1, 0]


def test_repaint_happens_once_per_restore(winforms):
    native = winforms.window.native
    launcher.bind_restore_repaint(winforms.window)
    launcher.bind_restore_repaint(winforms.window)
    assert len(native.Resize.handlers) == 1
    for window_state, repaints in [('normal', 0), ('max', 0), ('min', 0), ('normal', 1), ('normal', 1), ('min', 1), ('max', 2)]:
        native.WindowState = window_state
        native.Resize.fire()
        assert native.webview.repaints == repaints, window_state
    assert native.webview.Visible
