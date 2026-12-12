# Shared helpers for the visual check (Windows 11 only): places, Marionette client (chrome
# context), screen capture, real mouse/keyboard input, CCSS install, stopping Firefox.
# Standard library + ctypes + Pillow. Imported by shoot.py, shoot_case.py, compare.py, scene.py.
import ctypes
import json
import os
import re
import shutil
import socket
import subprocess
import tarfile
import tempfile
import time

from PIL import Image, ImageGrab

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..'))
# WORK: the work folder with fx<version>\ (Firefox builds) and profiles\
# (no default: the repository names no local path, 2026-12-05)
WORK = os.environ.get('CCSS_WORK') or ''
if not WORK:
    raise SystemExit('set CCSS_WORK to the work folder outside the repository')
# SHOTS: where scene.py writes screenshots
SHOTS = os.environ.get('CCSS_SHOTS') or os.path.join(WORK, 'shots')


def assert_outside_repo(path):
    """Screenshots, profiles and reports never go inside the repository (procedure: 画面の比較)."""
    full = os.path.normcase(os.path.abspath(path)).rstrip('\\/') + os.sep
    repo = os.path.normcase(REPO).rstrip('\\/') + os.sep
    if full.startswith(repo):
        raise SystemExit(f'output folder {path} is inside the repository ({REPO}); '
                         'screenshots and reports must stay outside it')


def git():
    g = shutil.which('git')
    if g:
        return g
    for p in (r'C:\Program Files\Git\cmd\git.exe', r'C:\Program Files\Git\bin\git.exe'):
        if os.path.exists(p):
            return p
    raise SystemExit('git not found')


def short_rev(rev):
    return subprocess.run([git(), '-C', REPO, 'rev-parse', '--short', rev], check=True,
                          capture_output=True, text=True).stdout.strip()


# ---------------------------------------------------------------- case.json
CASE_STR = ('case', 'why', 'rev', 'commit', 'firefox', 'time')
PLANNED = 'planned.json'  # the cases shoot.py was asked to shoot, written at its start


def read_planned(d):
    """(list of case names, None), (None, None) for a set without planned.json (made before
    2026-12-05), or (None, what is wrong)"""
    p = os.path.join(d, PLANNED)
    if not os.path.exists(p):
        return None, None
    try:
        with open(p, encoding='utf-8-sig') as f:
            m = json.load(f)
    except (OSError, ValueError) as e:
        return None, f'{PLANNED} unreadable ({type(e).__name__})'
    v = m.get('cases') if isinstance(m, dict) else None
    if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
        return None, f'{PLANNED}: "cases" is not a list of strings'
    return v, None
CASE_LIST = ('scenes', 'failed', 'options')


def read_case(path):
    """(case.json as a dict, None) or (None, what is wrong). Checks the fields shoot.py and
    compare.py use and the type of each, so that a damaged file is that case's failure and
    does not stop the run (review, 2026-12-05: "failed": [1] stopped shoot.py, and
    "files": null stopped compare.py). 'files' (lists the PNGs this run wrote) is optional:
    sets from before 2026-12-04 have none."""
    try:
        with open(path, encoding='utf-8-sig') as f:
            m = json.load(f)
    except (OSError, ValueError) as e:
        return None, f'unreadable ({type(e).__name__})'
    if not isinstance(m, dict):
        return None, 'not an object'
    for k in CASE_STR:
        if not isinstance(m.get(k), str):
            return None, f'"{k}" is not a string'
    for k in CASE_LIST + (('files',) if 'files' in m else ()):
        v = m.get(k)
        if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
            return None, f'"{k}" is not a list of strings'
    if 'files' in m and not all(x.endswith('.png') and os.path.basename(x) == x for x in m['files']):
        return None, '"files" holds a name that is not a PNG in the case folder'
    return m, None


# ---------------------------------------------------------------- input (user32)
user32 = ctypes.windll.user32
MOUSE_LEFTDOWN, MOUSE_LEFTUP, MOUSE_RIGHTDOWN, MOUSE_RIGHTUP = 2, 4, 8, 16


def cursor(x, y):
    # SetCursorPos returns 0 when it fails: raise, so that a drag that never moved is no
    # capture (review, 2026-12-05: every move failing still ended with 0)
    if not user32.SetCursorPos(int(x), int(y)):
        raise OSError(f'SetCursorPos({int(x)}, {int(y)}) failed: {ctypes.WinError()}')


def mouse_down():
    user32.mouse_event(MOUSE_LEFTDOWN, 0, 0, 0, None)


def mouse_up():
    user32.mouse_event(MOUSE_LEFTUP, 0, 0, 0, None)


def right_click(x, y):
    cursor(x, y)
    time.sleep(0.15)
    user32.mouse_event(MOUSE_RIGHTDOWN, 0, 0, 0, None)
    time.sleep(0.06)
    user32.mouse_event(MOUSE_RIGHTUP, 0, 0, 0, None)


def esc():
    user32.keybd_event(0x1B, 0, 0, None)
    user32.keybd_event(0x1B, 0, 2, None)


def hide_cursor():
    cursor(2500, 1590)


# ---------------------------------------------------------------- capture
def covering_windows(x, y, w, h):
    """Visible windows of other programs that lie above the topmost Firefox window and
    overlap the screen rectangle: (process name, title) for each."""
    if os.name != 'nt':
        return []
    from ctypes import wintypes
    u, k, dwm = ctypes.windll.user32, ctypes.windll.kernel32, ctypes.windll.dwmapi
    found, out = [], []
    proto = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    def name_of(hwnd):
        pid = wintypes.DWORD()
        u.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        hp = k.OpenProcess(0x1000, False, pid.value)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not hp:
            return '?'
        buf, n = ctypes.create_unicode_buffer(520), wintypes.DWORD(520)
        ok = k.QueryFullProcessImageNameW(hp, 0, buf, ctypes.byref(n))
        k.CloseHandle(hp)
        return os.path.basename(buf.value).lower() if ok else '?'

    def each(hwnd, _):  # top of the z-order first
        if not u.IsWindowVisible(hwnd) or u.IsIconic(hwnd):
            return True
        cloaked = wintypes.DWORD()
        dwm.DwmGetWindowAttribute(hwnd, 14, ctypes.byref(cloaked), 4)  # DWMWA_CLOAKED
        if cloaked.value:
            return True
        r = wintypes.RECT()
        u.GetWindowRect(hwnd, ctypes.byref(r))
        if r.right <= x or r.left >= x + w or r.bottom <= y or r.top >= y + h:
            return True
        prog = name_of(hwnd)
        if prog == 'firefox.exe':
            n = u.GetWindowTextLengthW(hwnd)
            if n:  # a browser window: what lies below it does not show
                return False
            return True  # a popup of Firefox (menus, panels)
        t = ctypes.create_unicode_buffer(256)
        u.GetWindowTextW(hwnd, t, 256)
        found.append((prog, t.value))
        return True
    u.EnumWindows(proto(each), 0)
    # the shell's own layers (taskbar, input host) do not count
    return [f for f in found if f[0] not in ('textinputhost.exe', 'shellexperiencehost.exe', 'startmenuexperiencehost.exe', 'searchhost.exe')]


def grab(x, y, w, h):
    """The screen rectangle (screen pixels) as an RGB image. Same GDI copy as the old
    .NET CopyFromScreen (no CAPTUREBLT). Stops when a window of another program covers
    part of it."""
    cover = covering_windows(int(x), int(y), int(w), int(h))
    if cover:
        raise RuntimeError(f'another window covers the capture: {cover}')
    return ImageGrab.grab(bbox=(int(x), int(y), int(x) + int(w), int(y) + int(h)))


def save_rect(path, x, y, w, h):
    grab(x, y, w, h).save(path)


def save_zoom(path, x, y, w, h, scale=3):
    im = grab(x, y, w, h)
    if scale != 1:
        im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    im.save(path)


# ---------------------------------------------------------------- Marionette
PRELUDE = ("const w=Services.wm.getMostRecentWindow('navigator:browser'); const g=w.gBrowser; "
           "const sleep=ms=>new Promise(r=>w.setTimeout(r,ms));\n")


class JsError(Exception):
    pass


class Marionette:
    """Minimal Marionette client in the chrome context.
    js(script) runs chrome JS with `w` (browser window), `g` (gBrowser) and `sleep(ms)` defined;
    the script may return a promise. raw(script) runs it without those."""

    def __init__(self, port=2828, tries=90, script_timeout=90000, recv_timeout=100):
        self.id = 0
        for _ in range(tries):
            try:
                self.s = socket.create_connection(('127.0.0.1', port), timeout=30)
                self._read()
                r = self.send('WebDriver:NewSession', {'capabilities': {}})
                if 'sessionId' not in json.dumps(r):
                    raise OSError(f'no session: {r}')
                self.send('Marionette:SetContext', {'value': 'chrome'})
                if script_timeout:
                    self.send('WebDriver:SetTimeouts', {'script': script_timeout})
                self.s.settimeout(recv_timeout)
                return
            except (OSError, ValueError):
                try:
                    self.s.close()
                except Exception:
                    pass
                time.sleep(1)
        raise SystemExit('could not connect to marionette')

    def timeout(self, sec):
        self.s.settimeout(sec)

    def _read(self):
        n = b''
        while True:
            c = self.s.recv(1)
            if not c:
                raise OSError('marionette EOF')
            if c == b':':
                break
            n += c
        n = int(n)
        buf = b''
        while len(buf) < n:
            part = self.s.recv(n - len(buf))
            if not part:
                raise OSError('marionette EOF')
            buf += part
        return json.loads(buf.decode('utf-8'))

    def send(self, cmd, params):
        self.id += 1
        data = json.dumps([0, self.id, cmd, params], separators=(',', ':')).encode('utf-8')
        self.s.sendall(str(len(data)).encode('ascii') + b':' + data)
        return self._read()

    def raw(self, script):
        r = self.send('WebDriver:ExecuteScript', {'script': script, 'args': []})
        if r[2]:
            raise JsError(r[2].get('message', r[2]))
        return (r[3] or {}).get('value')

    def js(self, script):
        return self.raw(PRELUDE + script)


# ---------------------------------------------------------------- CCSS install
def _opt_path(n):
    # 'name' -> css/<any folder>/name.css; 'folder/name' -> css/folder/name.css; 'config/name' -> config/name.css
    if n.startswith('config/'):
        return re.escape(n)
    if '/' in n:
        return 'css/' + re.escape(n)
    return 'css/[^"]*/' + re.escape(n)


def install_ccss(rev, profile, enable=(), disable=(), disable_all=False):
    """Exports current/ of the repository at `rev` into <profile>\\chrome and toggles @import lines
    of userChrome.css and userContent.css (an option is looked up in both; disable_all only touches
    userChrome.css and keeps the Nova modules, which keep the look without Nova under every option
    set). Returns the log lines."""
    chrome = os.path.join(profile, 'chrome')
    if os.path.exists(chrome):
        shutil.rmtree(chrome)
    os.makedirs(profile, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='ccss-vis-') as tmp:
        tar = os.path.join(tmp, 'c.tar')
        subprocess.run([git(), '-C', REPO, 'archive', '--format=tar', '-o', tar, rev, 'current'], check=True)
        with tarfile.open(tar) as t:
            t.extractall(tmp, filter='data')
        shutil.move(os.path.join(tmp, 'current'), chrome)
    texts = {}
    for name in ('userChrome.css', 'userContent.css'):
        with open(os.path.join(chrome, name), encoding='utf-8-sig', newline='') as f:
            texts[name] = f.read()
    log = []
    if disable_all:
        pat = re.compile(r'(?m)^(@import "\./css/(?!generalui/nova_classic_appearance)[^"]*\.css";)')
        log.append(f'disable all: {len(pat.findall(texts["userChrome.css"]))}')
        texts['userChrome.css'] = pat.sub(r'/* \1', texts['userChrome.css'])

    def toggle(n, pat, repl, verb, err):
        hits = [name for name, t in texts.items() if pat.search(t)]
        if not hits:
            raise SystemExit(f'option not found or already {err}: {n}')
        for name in hits:
            texts[name] = pat.sub(repl, texts[name])
        log.append(f'{verb} {n} ({", ".join(hits)})')

    for n in disable:
        toggle(n, re.compile(r'(?m)^(@import "\./' + _opt_path(n) + r'\.css";)'), r'/* \1', 'disable', 'off')
    for n in enable:
        toggle(n, re.compile(r'/\* ?(@import "\./' + _opt_path(n) + r'\.css";)'), r'\1', 'enable', 'on')
    for name, t in texts.items():
        with open(os.path.join(chrome, name), 'w', encoding='utf-8', newline='') as f:
            f.write(t)
    return log


# ---------------------------------------------------------------- Firefox process
def fx_pids():
    """The processes of the Firefox builds under CCSS_WORK (never another Firefox of the machine)."""
    r = subprocess.run(['powershell', '-NoProfile', '-Command',
                        'Get-Process firefox -ErrorAction SilentlyContinue | ForEach-Object { "$($_.Id)|$($_.Path)" }'],
                       capture_output=True, text=True, errors='replace')
    root = os.path.normcase(os.path.abspath(WORK)) + os.sep
    return [x.split('|', 1)[0] for x in r.stdout.splitlines()
            if '|' in x and os.path.normcase(x.split('|', 1)[1].strip()).startswith(root)]


def fx_running():
    return bool(fx_pids())


def stop_fx():
    pids = fx_pids()
    if not pids:
        return
    subprocess.run(['taskkill', '/F'] + [y for x in pids for y in ('/PID', x)], capture_output=True)
    for _ in range(50):
        if not fx_running():
            break
        time.sleep(0.2)
    time.sleep(0.5)


POLICIES = os.path.join(HERE, 'policies.json')
with open(POLICIES, encoding='utf-8') as _f:
    # the test data every compared Firefox must have: no updates, 90 dummy bookmarks on the
    # bookmarks toolbar (enough to overflow it, so that #PlacesChevron shows)
    BOOKMARKS = len(json.load(_f)['policies']['Bookmarks'])


# The search button of the address bar shows a magnifier until the default engine's icon has
# loaded, then the icon: which one a capture got depended on load speed. Wait for the icon (up
# to 10 s) and have the button take it. Chrome JS for Marionette.js(), part of BM_SORT.
SEARCH_ICON = r"""
  try {
    await Services.search.init();
    const engine = await Services.search.getDefault();
    for (let i = 0; i < 50 && !(await engine.getIconURL()); i++) await sleep(200);
    const sw = w.gURLBar?.searchModeSwitcher;
    if (sw) { await sw.updateSearchIcon(); await sleep(300); }
  } catch (e) {}
"""


# Bookmarks from distribution\policies.json arrive a while after startup, in no fixed order, and
# the last one can arrive only at the next start (2026-12-05: 89 of 90 in the 1st start). So the
# 1st start waits until the toolbar stops changing, the 2nd start waits for all of them (setup
# in shoot_case.py fails the case if they are not there); both then sort it by title (Bookmark 1,
# 2, ...). scene.py waits until stable too. Chrome JS for Marionette.js(); @UNTIL@ is the condition
# to keep waiting, e.g. 'same < 6'. Leaves `kids` (the toolbar's bookmarks) defined.
BM_SORT = r"""
  const {PlacesUtils} = ChromeUtils.importESModule('resource://gre/modules/PlacesUtils.sys.mjs');
  const BM = PlacesUtils.bookmarks;
  let kids = [];
  for (let i = 0, same = 0, last = -1; i < 120 && @UNTIL@; i++) {
    kids = (await PlacesUtils.promiseBookmarksTree(BM.toolbarGuid)).children || [];
    same = (kids.length > 0 && kids.length == last) ? same + 1 : 0; last = kids.length;
    if (@UNTIL@) await sleep(500);
  }
  const key = t => (t || '').replace(/\d+/g, d => d.padStart(6, '0'));
  kids.sort((a, b) => key(a.title) < key(b.title) ? -1 : key(a.title) > key(b.title) ? 1 : 0);
  if (kids.length) await BM.reorder(BM.toolbarGuid, kids.map(k => k.guid));
""" + SEARCH_ICON


def start_fx(fx, profile):
    exe = os.path.join(WORK, f'fx{fx}', 'firefox.exe')
    if not os.path.exists(exe):
        raise SystemExit(f'no Firefox at {exe}')
    # every Firefox compared must load the same test data (review, 2026-12-05: nothing checked
    # that the policies.json of a build was there and the same)
    pol = os.path.join(WORK, f'fx{fx}', 'distribution', 'policies.json')
    with open(POLICIES, encoding='utf-8') as f:
        want = json.load(f)
    try:
        with open(pol, encoding='utf-8-sig') as f:
            have = json.load(f)
    except (OSError, ValueError):
        have = None
    if have != want:
        raise SystemExit(f'{pol} is missing or differs from tools/visual/policies.json: copy that file there')
    # a profile last used by a newer Firefox makes an older one stop at a modal "older version"
    # dialog that nothing here can answer
    try:
        with open(os.path.join(profile, 'compatibility.ini'), encoding='utf-8') as f:
            m = re.search(r'(?m)^LastVersion=(\d+)', f.read())
    except OSError:
        m = None
    want_major = int(re.match(r'\d+', str(fx)).group())
    if m and int(m.group(1)) > want_major:
        raise SystemExit(f'{profile} was last used by Firefox {m.group(1)}; Firefox {want_major} would stop at a dialog: use a profile of that version')
    # chrome-context scripts need system access: Firefox 159 reads it only from the environment
    # (the -remote-allow-system-access flag is ignored there)
    env = dict(os.environ, MOZ_REMOTE_ALLOW_SYSTEM_ACCESS='1')
    return subprocess.Popen([exe, '-profile', profile, '-no-remote', '-marionette', '-remote-allow-system-access'],
                            env=env)


def pref_line(kv):
    """'name=value' (value as in user.js: true, 3, "text") -> a user_pref() line for user.js."""
    k, sep, v = kv.partition('=')
    if not sep or not re.fullmatch(r'[\w.-]+', k) or not v.strip():
        raise SystemExit(f'--pref wants name=value, got {kv!r}')
    return f'user_pref("{k}", {v.strip()});\n'
