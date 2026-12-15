# Scenes that the fixed cases do not show: a tab mid-drag, the new-UI prefs switched, the find bar, ...
# (procedure: 操作や設定を切り替えた状態の確認). Each command restarts Firefox <work>\fx<fx> with the profile <work>\profiles\fx<fx>,
# puts CCSS from --rev in it (with --enable / --disable options), drives it through Marionette and
# writes the screenshots to <work>\shots (CCSS_SHOTS), never inside the repository.
#
#   python3 -I tools/visual/scene.py tabdrag --fx 150 --rev master --name drag-150
#   python3 -I tools/visual/scene.py newui --fx 150 --rev master --name newui-on --new-ui
#   python3 -I tools/visual/scene.py compose --out x.png "149|a.png" "150|b.png|0,0,700,30|2"
#
# --fx defaults to the environment variable CCSS_FX. Run `scene.py <command> -h` for each command's options.
import argparse
import base64
import json
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python -I leaves the script folder off sys.path
import vislib as V  # noqa: E402

mn = None


def out(name):
    return os.path.join(V.SHOTS, name + '.png')


def show(v):
    print(json.dumps(v, ensure_ascii=False, indent=1) if isinstance(v, (dict, list)) else v, flush=True)


def start(a, recv_timeout=30):
    """Restart Firefox with CCSS from a.rev; 2 pinned tabs + 3 normal tabs; window 1300x760 at 0,0."""
    global mn
    prof = os.path.join(V.WORK, 'profiles', f'fx{a.fx}')
    V.stop_fx()
    time.sleep(1)
    for line in V.install_ccss(a.rev, prof, enable=a.enable, disable=a.disable,
                               disable_all=getattr(a, 'disable_all', False)):
        print(line)
    print('rev:', V.short_rev(a.rev))
    # start from a fresh session (no leftover tab groups or tab order)
    for p in ('sessionstore.jsonlz4', 'sessionstore-backups'):
        p = os.path.join(prof, p)
        if os.path.isdir(p):
            shutil.rmtree(p, ignore_errors=True)
        elif os.path.exists(p):
            os.remove(p)
    V.start_fx(a.fx, prof)
    mn = V.Marionette(tries=60, recv_timeout=recv_timeout)
    time.sleep(3)
    # the bookmarks of policies.json come in no fixed order: sort them as shoot_case.py does, so
    # that two captures show the same toolbar (2026-12-05: 3, 4, 2, 5, ... in one of them)
    # the wait below can take up to 60 s (120 x 500 ms): longer than recv_timeout (review, 2026-12-05)
    mn.timeout(90)
    r = mn.js(("""return (async () => {
@BMSORT@
  const items = w.document.getElementById('PlacesToolbarItems');
  for (let i = 0; i < 50 && items && items.children.length < kids.length; i++) await sleep(100);
  await sleep(500);
  return {bookmarks: kids.length, toolbar: items ? items.children.length : null,
          first: items ? [...items.children].slice(0, 3).map(e => e.label) : null};
})();""").replace('@BMSORT@', V.BM_SORT.replace('@UNTIL@', f'kids.length < {V.BOOKMARKS}')))
    mn.timeout(recv_timeout)
    show(r)
    # both the stored bookmarks and the toolbar that is captured (review, 2026-12-05: the stored
    # count alone passed without a toolbar)
    if r['bookmarks'] != V.BOOKMARKS or r['toolbar'] != V.BOOKMARKS:
        V.stop_fx()
        raise SystemExit(f"bookmarks toolbar not ready: {r['bookmarks']} stored, {r['toolbar']} on the "
                         f"toolbar, of {V.BOOKMARKS} (run scene.py reset --fx {a.fx})")
    show(mn.js("""
const urls = ["about:robots","about:mozilla","about:logo","about:license","about:credits"];
while (g.tabs.length < 5) g.addTrustedTab(urls[g.tabs.length]);
for (let i = 0; i < 2; i++) if (!g.tabs[i].pinned) g.pinTab(g.tabs[i]);
w.moveTo(0, 0); w.resizeTo(1300, 760);
w.focus();
return {pinned: g.tabs.filter(t => t.pinned).length, tabs: g.tabs.length};
"""))
    V.hide_cursor()  # a tooltip under the mouse would show up in the capture
    return prof


# ---------------------------------------------------------------- commands
def cmd_tabdrag(a):
    """Press the mouse on tab --tab, move --dx px (a real OS drag), capture the tab strip mid-drag, then release.
    With --multi the next tab is multiselected too (stacked drag)."""
    start(a)
    time.sleep(2)
    sel = (f'g.selectedTab=g.tabs[{a.tab}]; g.addToMultiSelectedTabs(g.tabs[{a.tab + 1}]);' if a.multi
           else 'g.selectedTab=g.tabs[1];')
    x, y = mn.js(f"""w.focus(); {sel}
const q=g.tabs[{a.tab}].getBoundingClientRect();
return [Math.round(w.mozInnerScreenX+q.x+q.width/2), Math.round(w.mozInnerScreenY+q.y+q.height/2)];""")
    V.cursor(x, y)
    time.sleep(0.3)
    V.mouse_down()
    # the button is released whatever fails in between (review, 2026-12-05: a failed save
    # left it held down for the operations that followed)
    try:
        time.sleep(0.2)
        steps = 12
        for i in range(1, steps + 1):
            V.cursor(x + int(a.dx * i / steps), y)
            time.sleep(0.04)
        time.sleep(0.6)
        # Firefox must be in a tab drag before the capture counts: a drag session, and the
        # tab strip's own mark of it (review, 2026-12-05: a drag that never started passed)
        st = mn.js("""const ds = Cc['@mozilla.org/widget/dragservice;1'].getService(Ci.nsIDragService);
let s = null; try { s = ds.getCurrentSession(w); } catch (e) { s = ds.getCurrentSession(); }
return {session: !!s, movingtab: g.tabContainer.hasAttribute('movingtab'),
        dragtarget: w.document.querySelectorAll('tab[dragtarget]').length};""")
        if not (st['session'] and (st['movingtab'] or st['dragtarget'])):
            raise SystemExit(f'no tab drag in Firefox ({st}): nothing captured')
        V.save_zoom(out(a.name), 0, 0, 900, 34, 2)
        if a.probe:
            show(mn.js(a.probe))
    finally:
        V.esc()
        time.sleep(0.2)
        V.mouse_up()
    print(f'drag at {x},{y} dx {a.dx}')


def cmd_tabs(a):
    """The tab strip with a pinned tab selected (-sel0) and with a normal tab selected (-sel2), and a wider strip (-full)."""
    start(a)
    time.sleep(2)
    for i in (0, 2):
        mn.js(f'w.focus(); g.selectedTab=g.tabs[{i}]; return 1')
        time.sleep(1)
        V.save_zoom(out(f'{a.name}-sel{i}'), 0, 0, a.w, a.h)
    V.save_rect(out(f'{a.name}-full'), 0, 0, 1310, 110)


def cmd_theme(a):
    """Switch to a built-in theme (--theme: an add-on id), then capture the toolbars.
    The profile keeps that theme: switch back with --theme default-theme@mozilla.org."""
    start(a, 20)
    show(mn.js("""const {AddonManager}=ChromeUtils.importESModule('resource://gre/modules/AddonManager.sys.mjs');
return (async()=>{ const a=await AddonManager.getAddonByID('@ID@'); await a.enable(); return a.id; })();""".replace('@ID@', a.theme)))
    time.sleep(3)
    V.save_zoom(out(a.name), 0, 0, 900, 100, 2)


def cmd_hdrtheme(a):
    """Install the test theme with a header image (hdrtheme/, theme_frame -> :root[lwtheme-image])
    as a temporary add-on, then capture the tab strip."""
    start(a, 20)
    path = os.path.join(V.HERE, 'hdrtheme')
    show(mn.js("""const {AddonManager}=ChromeUtils.importESModule('resource://gre/modules/AddonManager.sys.mjs');
return (async()=>{
  const a = await AddonManager.installTemporaryAddon(new FileUtils.File(@PATH@));
  await sleep(2500);
  g.selectedTab = g.tabs[2];
  w.document.documentElement.removeAttribute('remotecontrol');
  return {id: a.id, lwthemeImage: w.document.documentElement.getAttribute('lwtheme-image'), version: Services.appinfo.version};
})();""".replace('@PATH@', json.dumps(path))))
    time.sleep(2)
    V.save_zoom(out(a.name), 0, 0, 900, 90, 2)


NEWUI_PREFS = r'browser\.search\.widget\.new|trustPanel\.featureGate|"sidebar\.revamp"|sidebar\.verticalTabs|nimbus\.rollouts|optoutstudies|https_first|localDomains|suffixwhitelist'


def load_page(url, fixup=False):
    """Load url in the selected tab and wait until it has loaded, an error page (about:neterror,
    about:certerror, ...) came instead, or 20 s passed; SystemExit unless url loaded (review,
    2026-12-05: newui shot an http connection error as if the page were there; then any about:
    page ended the wait, so the about:logo shown before the load failed it)."""
    how = 'fixupAndLoadURIString(@URL@, ' if fixup else 'loadURI(Services.io.newURI(@URL@), '
    r = mn.js(("""return (async () => {
  // compare in the browser's own spelling (trailing /, host case, :443 dropped)
  const want = Services.io.newURI(@URL@).spec;
  const ERR = ['about:neterror', 'about:certerror', 'about:blocked', 'about:httpsonlyerror', 'about:tabcrashed'];
  g.@HOW@{ triggeringPrincipal: Services.scriptSecurityManager.getSystemPrincipal() });
  const b = g.selectedBrowser;
  let i = 0;
  for (; i < 200; i++) {
    await sleep(100);
    const doc = b.documentURI ? b.documentURI.spec : '';
    // the page asked for, or an error page in its place; not the about: page shown before it
    if (!b.webProgress.isLoadingDocument && (doc == want || ERR.some(e => doc.startsWith(e)))) break;
  }
  return { want, url: g.currentURI.spec, doc: b.documentURI ? b.documentURI.spec : '', loading: b.webProgress.isLoadingDocument };
})();""").replace('@HOW@', how).replace('@URL@', json.dumps(url)))
    if r['loading'] or r['doc'] != r['want']:
        raise SystemExit(f'{url} did not load: {json.dumps(r)}')
    return r


HTTP_PORT = 8765


def cmd_newui(a):
    """Fx148: new search bar (browser.search.widget.new), trust panel (browser.urlbar.trustPanel.featureGate),
    revamped sidebar (sidebar.revamp). With --new-ui the three prefs are true, else false (Nimbus off).
    Puts the search bar on the nav bar, shoots an https and an http page (toolbar area, zoomed) and the
    history sidebar. The http page is http://plain.test:8765/, served by this command for as long as it
    runs (a server started by hand was left running after the check, 2026-12-05)."""
    import functools
    import http.server
    import tempfile
    import threading
    import urllib.parse

    # the https shot must show an https page (review, 2026-12-05: an http URL was accepted)
    u = urllib.parse.urlsplit(a.https_url)
    if u.scheme != 'https' or not u.hostname:
        raise SystemExit(f'--https-url must be an https:// URL: {a.https_url}')

    class Server(http.server.ThreadingHTTPServer):
        # on Windows SO_REUSEADDR lets a second server bind a port in use: refuse that instead
        allow_reuse_address = False

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    with tempfile.TemporaryDirectory(prefix='ccss-newui-') as root:
        with open(os.path.join(root, 'index.html'), 'w', encoding='utf-8') as f:
            f.write('<!DOCTYPE html><title>plain http</title><p>plain http</p>\n')
        try:
            srv = Server(('127.0.0.1', HTTP_PORT), functools.partial(Quiet, directory=root))
        except OSError as e:
            raise SystemExit(f'port {HTTP_PORT} is in use ({e}): stop what listens there, '
                             'such as a python -m http.server left running')
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            saved = newui_save(a)
            try:
                newui(a)
            finally:
                newui_restore(a, saved)
        finally:
            srv.shutdown()
            srv.server_close()


NEWUI_SHOTS = ('https', 'http', 'sidebar')


NEWUI_FILES = ('user.js', 'prefs.js')


def newui_save(a):
    """The scene profile's user.js and prefs.js as they are before newui (None: no such file).
    newui_restore() writes them back byte for byte, also when newui failed (review, 2026-12-05:
    sidebar.revamp=true and Nimbus off stayed for the next scenes; then the first fix put back
    an older user.js and dropped prefs that were there before newui)."""
    prof = os.path.join(V.WORK, 'profiles', f'fx{a.fx}')
    V.stop_fx()  # prefs.js as Firefox last wrote it
    saved = {}
    for n in NEWUI_FILES:
        p = os.path.join(prof, n)
        if os.path.exists(p):
            with open(p, 'rb') as f:
                saved[n] = f.read()
        else:
            saved[n] = None
    return saved


def newui_restore(a, saved):
    prof = os.path.join(V.WORK, 'profiles', f'fx{a.fx}')
    V.stop_fx()  # Firefox writes prefs.js when it quits: stop it first
    for n, data in saved.items():
        p = os.path.join(prof, n)
        if data is None:
            if os.path.exists(p):
                os.remove(p)
        else:
            with open(p, 'wb') as f:
                f.write(data)


def newui(a):
    import re
    # no images of an earlier run under this name: a run that fails half way must not leave a set
    # of new and old images (review, 2026-12-05)
    for k in NEWUI_SHOTS:
        if os.path.exists(out(f'{a.name}-{k}')):
            os.remove(out(f'{a.name}-{k}'))
    prof = os.path.join(V.WORK, 'profiles', f'fx{a.fx}')
    v = 'true' if a.new_ui else 'false'
    extra = [f'user_pref("browser.search.widget.new", {v});',
             f'user_pref("browser.urlbar.trustPanel.featureGate", {v});',
             f'user_pref("sidebar.revamp", {v});',
             'user_pref("sidebar.verticalTabs", false);',
             'user_pref("nimbus.rollouts.enabled", false);',
             'user_pref("dom.security.https_first", false);',
             'user_pref("network.dns.localDomains", "plain.test");',
             'user_pref("browser.fixup.domainsuffixwhitelist.test", true);',
             'user_pref("dom.security.https_first_schemeless", false);',
             'user_pref("app.shield.optoutstudies.enabled", false);']
    with open(os.path.join(prof, 'user.js'), encoding='utf-8-sig') as f:
        lines = [ln for ln in f.read().splitlines() if not re.search(NEWUI_PREFS, ln)]
    with open(os.path.join(prof, 'user.js'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines + extra) + '\n')
    start(a)
    time.sleep(2)
    probe = """const d = w.document; w.focus();
const cs = (sel, props) => { const e = d.querySelector(sel); if (!e) return null; const s = w.getComputedStyle(e); const r = e.getBoundingClientRect();
  const o = { cls: e.className, disp: s.display, w: Math.round(r.width), h: Math.round(r.height) }; for (const p of props) o[p] = s.getPropertyValue(p); return o; };
return {
  v: Services.appinfo.version,
  prefs: ["browser.search.widget.new", "browser.urlbar.trustPanel.featureGate", "sidebar.revamp"].map(p => p + "=" + Services.prefs.getBoolPref(p, null)),
  searchbar: cs("#searchbar", ["background-color"]),
  searchbarNew: cs("#searchbar-new", ["font-size", "border-radius"]),
  searchbarNewBg: cs("#searchbar-new > .urlbar-background", ["background-color", "border-top-width", "border-top-color", "border-radius"]),
  searchbarNewGo: cs("#searchbar-new .urlbar-go-button", ["visibility"]),
  identityIcon: cs("#identity-icon", ["list-style-image"]),
  trust: cs("#trust-icon-container", ["list-style-image", "background-image", "color", "fill"]),
  trustIcon: cs("#trust-icon", ["list-style-image", "background-image", "content", "fill"]),
  sidebarMain: cs("#sidebar-main", ["background-color", "color"]),
  sidebarBox: cs("#sidebar-box", ["background-color", "color", "--sidebar-background-color"]),
};"""
    mn.js("""w.CustomizableUI.addWidgetToArea("search-container", "nav-bar");
g.selectedTab = g.tabs[2];
return true;""")
    load_page(a.https_url)
    time.sleep(2)
    print('--- https')
    show(mn.js(probe))
    V.save_zoom(out(f'{a.name}-https'), 0, 0, 1300, 130, 2)
    load_page('http://plain.test:8765/', fixup=True)
    time.sleep(2)
    print('--- http')
    show(mn.js("""const d = w.document; const e = d.querySelector("#trust-icon-container"); const i = d.querySelector("#identity-box");
return { trust: e && e.className, identity: i && i.className, url: g.currentURI.spec };"""))
    V.save_zoom(out(f'{a.name}-http'), 0, 0, 1300, 130, 2)
    mn.js('return (async () => { await w.SidebarController.show("viewHistorySidebar"); return true; })();')
    time.sleep(3)
    print('--- sidebar')
    show(mn.js(probe))
    V.save_rect(out(f'{a.name}-sidebar'), 0, 0, 1300, 760)


def cmd_urlbarmenu(a):
    """Fx142: open the URL bar results, select a row and capture the popup (the result's "..." menu button).
    --strip-old removes the old class .urlbarView-button-menu, as a later Firefox that adds only the new name would."""
    start(a)
    time.sleep(2)
    js = """return (async () => {
w.focus();
w.gURLBar.focus(); w.gURLBar.search(@Q@);
for (let i=0;i<50 && !(w.gURLBar.view.isOpen && w.document.querySelectorAll('.urlbarView-row:not([hidden])').length>@ROW@);i++) await sleep(100);
if (@STRIP@) for (const b of w.document.querySelectorAll('.urlbarView-button-result-menu')) b.classList.remove('urlbarView-button-menu');
w.gURLBar.view.selectedRowIndex = @ROW@;
await sleep(300);
const row=w.document.querySelectorAll('.urlbarView-row:not([hidden])')[@ROW@];
const b=row.querySelector('.urlbarView-button-result-menu');
const rr=x=>{const q=x.getBoundingClientRect(); return [q.x,q.y,q.width,q.height].map(Math.round).join(',')};
const cs=w.getComputedStyle(b);
// which element is on top at the centre of the button
const q=b.getBoundingClientRect(); const top=w.document.elementFromPoint(q.x+q.width/2, q.y+q.height/2);
return {cls:b.className, z:cs.zIndex, pos:cs.position, row:rr(row), btn:rr(b), top: top && (top.className||top.localName), sx:w.mozInnerScreenX, sy:w.mozInnerScreenY};
})();"""
    err = None
    try:
        show(mn.js(js.replace('@Q@', json.dumps(a.query)).replace('@ROW@', str(a.row))
                   .replace('@STRIP@', 'true' if a.strip_old else 'false')))
    except V.JsError as e:  # e.g. no such row, or the row has no menu button
        err = e
    time.sleep(1)
    V.save_rect(out(a.name), 0, 0, 1310, 420)
    if err:
        # the image is kept for investigation, but the run fails: it does not show the row and
        # its menu button, so it is no check (review, 2026-12-05: it ended with 0)
        raise SystemExit(f'JS error: {err}; the URL bar result or its menu button was not found; '
                         f'{out(a.name)} shows what was there, not the result to check')


def cmd_findbar(a):
    """Open the find bar on about:license with a search term, capture the window."""
    start(a, 20)
    time.sleep(2)
    show(mn.js("""w.focus();
g.selectedTab = g.tabs[3];
return (async () => { const fb = await g.getFindBar(); fb.open(); fb._findField.value = "license"; fb.onFindAgainCommand(false);
  return { v: Services.appinfo.version, hidden: fb.hidden, h: fb.getBoundingClientRect().height, top: fb.getBoundingClientRect().top }; })();"""))
    time.sleep(2)
    V.save_rect(out(a.name), 0, 0, 1300, 760)


def cmd_addons(a):
    """Open about:addons on the theme list (built-in themes = add-on cards), capture the window."""
    start(a, 20)
    time.sleep(2)
    show(mn.js("""w.focus();
g.selectedTab = g.addTrustedTab("about:addons");
return (async () => {
  await sleep(2500);
  const cw = g.selectedBrowser.contentWindow;
  await cw.loadView("addons://list/theme");
  await sleep(2500);
  const c = cw.document.querySelector(".list > .addon");
  const s = c && cw.getComputedStyle(c);
  return { v: Services.appinfo.version, cards: cw.document.querySelectorAll(".list > .addon").length, addonCards: cw.document.querySelectorAll("addon-card").length,
           parent: cw.document.querySelector("addon-card")?.parentElement?.className, inner: cw.document.querySelector("addon-card .addon")?.className,
           border: s && (s.borderBottomWidth + " " + s.borderBottomStyle + " " + s.borderBottomColor),
           borderColorVar: cw.getComputedStyle(cw.document.documentElement).getPropertyValue("--border-color") };
})();"""))
    time.sleep(1)
    V.save_rect(out(a.name), 0, 0, 1300, 760)


def snapshot(name, chrome=False):
    """Firefox's own drawing of the page of the selected tab (chrome=True: of the whole window)
    into <work>/shots/<name>.png, without a screen capture (the Screenshots overlay in the page).
    Popups are not drawn."""
    wg = 'w.browsingContext' if chrome else 'g.selectedBrowser.browsingContext'
    d = mn.js(f"""const wg = {wg}.currentWindowGlobal; return (async () => {{
  const bmp = await wg.drawSnapshot(null, 1, "white");
  const c = w.document.createElementNS("http://www.w3.org/1999/xhtml", "canvas");
  c.width = bmp.width; c.height = bmp.height; c.getContext("2d").drawImage(bmp, 0, 0);
  return c.toDataURL("image/png"); }})();""")
    with open(out(name), 'wb') as f:
        f.write(base64.b64decode(d.split(',', 1)[1]))
    print('saved', out(name), flush=True)


def pointer(actions):
    """Mouse actions in the page of the selected tab (WebDriver actions, page coordinates)."""
    mn.send('Marionette:SetContext', {'value': 'content'})
    try:
        mn.send('WebDriver:PerformActions', {'actions': [{'type': 'pointer', 'id': 'm', 'parameters': {'pointerType': 'mouse'}, 'actions': actions}]})
    finally:
        mn.send('Marionette:SetContext', {'value': 'chrome'})


def cmd_screenshots(a):
    """The Screenshots overlay (userContent.css reaches its shadow tree): <name>-panel (the window
    with the Save full page / visible panel), <name>-initial (the page with the overlay before a
    selection), <name>-selected (a region with the size label and the button bar), <name>-preview
    (the window with the preview of the visible part)."""
    start(a)
    mn.send('WebDriver:SetTimeouts', {'script': 120000})
    mn.timeout(130)
    time.sleep(2)
    begin = f"""return (async () => {{ g.selectedTab = g.addTab({json.dumps(a.https_url)}, {{triggeringPrincipal: Services.scriptSecurityManager.getSystemPrincipal()}});
  await sleep(7000); w.ScreenshotsUtils.start(g.selectedBrowser, "ContextMenu"); await sleep(2500); return Services.appinfo.version; }})();"""
    show(mn.js(begin))
    snapshot(a.name + '-panel', chrome=True)
    snapshot(a.name + '-initial')
    move = lambda x, y, d=0: {'type': 'pointerMove', 'x': x, 'y': y, 'duration': d, 'origin': 'viewport'}
    pointer([move(300, 150), {'type': 'pointerDown', 'button': 0}, move(700, 400, 300), {'type': 'pointerUp', 'button': 0}])
    time.sleep(2.5)
    snapshot(a.name + '-selected')
    show(mn.js(begin))
    show(mn.js("""return (async () => { const b = w.document.querySelector("screenshots-buttons").shadowRoot.querySelector("#visible-page");
  b.click(); await sleep(3000); return "preview"; })();"""))
    snapshot(a.name + '-preview', chrome=True)


def cmd_bmpanel(a):
    """The bookmark editing panel (Ctrl+D) on about:robots: a screen capture of the panel and the
    padding of its content (Fx 151+: --panel-padding), the Save button's colors; the bookmark
    is removed afterwards."""
    start(a)
    mn.send('WebDriver:SetTimeouts', {'script': 60000})
    mn.timeout(70)
    time.sleep(2)
    r = mn.js("""w.focus(); return (async () => {
  g.selectedTab = g.addTab("about:robots", {triggeringPrincipal: Services.scriptSecurityManager.getSystemPrincipal()}); await sleep(2000);
  await w.PlacesCommandHook.bookmarkPage(); await sleep(2000);
  const d = w.document, p = d.getElementById("editBookmarkPanel"), r = p.getBoundingClientRect(), k = w.devicePixelRatio;
  const pad = (s) => { const e = d.querySelector(s); if (!e) return "none"; const c = w.getComputedStyle(e);
    return [c.paddingTop, c.paddingRight, c.paddingBottom, c.paddingLeft].join(" "); };
  const sb = d.getElementById("editBookmarkPanelDoneButton"), sr = sb && (sb.openOrClosedShadowRoot || sb.shadowRoot), sc = sb && w.getComputedStyle(sr?.querySelector(".button-background") || sr?.querySelector("button") || sb);
  return { v: Services.appinfo.version, state: p.state, x: (w.mozInnerScreenX + r.left) * k, y: (w.mozInnerScreenY + r.top) * k,
    w: r.width * k, h: r.height * k, dpr: k, content: pad("#editBookmarkPanelContent"), bottom: pad("#editBookmarkPanelBottomContent"),
    save: sc && [sb.localName + (sr ? " shadow" : ""), sc.backgroundColor, sc.color, sc.borderRadius].join(" / ") };
})();""")
    show(r)
    m = 12 * r['dpr']
    V.grab(r['x'] - m, r['y'] - m, r['w'] + 2 * m, r['h'] + 2 * m).convert('RGB').save(out(a.name))
    print('saved', out(a.name), flush=True)
    mn.js("""return (async () => { w.document.getElementById("editBookmarkPanel").hidePopup(); await sleep(500);
  for (let i = 0; i < 5; i++) { const bm = await w.PlacesUtils.bookmarks.fetch({url: "about:robots"}); if (!bm) break; await w.PlacesUtils.bookmarks.remove(bm); }
  return 1; })();""")


CHK_ROWS = r"""
const ROWS = [["c",0,0,0,"off"],["c",1,0,0,"on"],["c",0,1,0,"mixed"],["c",0,0,1,"dis off"],["c",1,0,1,"dis on"],["c",0,1,1,"dis mixed"],
  ["c",1,0,0,"focus"],["c",0,0,0,"hover"],["c",1,0,0,"hover on"],
  ["r",0,0,0,"r off"],["r",1,0,0,"r on"],["r",0,0,1,"r dis"],["r",1,0,1,"r dis on"],["r",1,0,0,"r focus"],["r",0,0,0,"r hover"]];
const box = doc.createElement("div");
box.id = "ccss-chk";
box.style.cssText = "position:fixed;left:0;top:@TOP@px;z-index:2147483647;display:flex;gap:10px;padding:6px;background:var(--background-color-box, Canvas);color:var(--text-color, CanvasText);font:13px sans-serif";
const col1 = doc.createElement("div"), col2 = doc.createElement("div");
col1.style.cssText = col2.style.cssText = "display:flex;flex-direction:column";
box.append(col1, col2);
for (const [k, c, ind, dis, label] of ROWS) {
  const row = doc.createElement("label"); row.style.cssText = "display:flex;align-items:center;height:22px;gap:4px";
  const i = doc.createElement("input"); i.type = k == "c" ? "checkbox" : "radio"; i.checked = !!c; i.indeterminate = !!ind; i.disabled = !!dis; i.name = "ccss" + label; i.dataset.l = label;
  row.append(i, label); col1.append(row);
  let x;
  if (k == "c") { x = doc.createXULElement("checkbox"); x.setAttribute("label", label); if (c) x.setAttribute("checked", "true"); if (ind) x.setAttribute("indeterminate", "true"); if (dis) x.setAttribute("disabled", "true"); }
  else { const g = doc.createXULElement("radiogroup"); x = doc.createXULElement("radio"); x.setAttribute("label", label); if (c) x.setAttribute("selected", "true"); if (dis) x.setAttribute("disabled", "true"); g.append(x); x = g; }
  x.dataset.l = label; x.style.height = "22px"; x.style.margin = "0";
  col2.append(x);
}
doc.documentElement.append(box);
const out = {}; for (const e of box.querySelectorAll("[data-l]")) { const t = e.localName == "input" ? e : e.querySelector(".checkbox-check, .radio-check") || e; const r = t.getBoundingClientRect();
  out[(e.localName == "input" ? "h " : "x ") + e.dataset.l] = [r.x, r.y, r.width, r.height].map(v => Math.round(v * 10) / 10).join(" "); }
return JSON.stringify(out);"""


def cmd_checkboxes(a):
    """Checkboxes and radio buttons in every state (off, on, indeterminate, disabled, keyboard focus,
    hover, pressed), as HTML inputs and XUL checkbox / radio, in about:preferences and in the browser
    window. Firefox's own drawing at scale 1 and 6 (--scale): <name>-page-<s> (focus on the checkbox
    "focus", pointer on "hover"), <name>-page2-<s> (focus on the radio "r focus", pointer on
    "hover on"), <name>-press-<s> / <name>-presson-<s> (button down on "hover" / "hover on"),
    <name>-win-<s> (the same rows in the browser window, no pointer). Prints the boxes of the
    controls (page coordinates; the window rows: top 100). --pref as in run, e.g.
    ui.systemUsesDarkTheme=1."""
    saved = None
    if a.pref:
        saved = newui_save(a)
        prof = os.path.join(V.WORK, 'profiles', f'fx{a.fx}')
        with open(os.path.join(prof, 'user.js'), 'a', encoding='utf-8') as f:
            for kv in a.pref:
                k, v = kv.split('=', 1)
                f.write(f'user_pref("{k}", {v});\n')
    try:
        start(a)
        mn.send('WebDriver:SetTimeouts', {'script': 60000})
        mn.timeout(70)
        time.sleep(2)
        mn.js('return (async () => { g.selectedTab = g.addTrustedTab("about:preferences"); await sleep(3000); return 1; })();')
        # the content context goes to the selected tab only after a switch to it
        hs = mn.send('WebDriver:GetWindowHandles', {})[3]
        hs = hs.get('value', hs) if isinstance(hs, dict) else hs
        mn.send('WebDriver:SwitchToWindow', {'handle': hs[-1], 'focus': True})

        def content(js):
            mn.send('Marionette:SetContext', {'value': 'content'})
            try:
                return mn.raw(js)
            finally:
                mn.send('Marionette:SetContext', {'value': 'chrome'})

        def snap(name, chrome, top):
            wg = 'w.browsingContext' if chrome else 'g.selectedBrowser.browsingContext'
            for sc in a.scale:
                d = mn.js(f"""const wg = {wg}.currentWindowGlobal; return (async () => {{
  const bmp = await wg.drawSnapshot(new w.DOMRect(0, {top}, 300, 400), {sc}, "white");
  const c = w.document.createElementNS("http://www.w3.org/1999/xhtml", "canvas");
  c.width = bmp.width; c.height = bmp.height; c.getContext("2d").drawImage(bmp, 0, 0);
  return c.toDataURL("image/png"); }})();""")
                with open(out(f'{a.name}-{name}-{sc}'), 'wb') as f:
                    f.write(base64.b64decode(d.split(',', 1)[1]))
                print('saved', out(f'{a.name}-{name}-{sc}'), flush=True)

        def at(key, down=False):
            x, y = [float(v) for v in boxes[key].split()[:2]]
            acts = [{'type': 'pointerMove', 'x': int(x + 6), 'y': int(y + 6), 'duration': 0, 'origin': 'viewport'}]
            pointer(acts + ([{'type': 'pointerDown', 'button': 0}] if down else []))
            time.sleep(0.8)

        def release():
            mn.send('Marionette:SetContext', {'value': 'content'})
            try:
                mn.send('WebDriver:ReleaseActions', {})
            finally:
                mn.send('Marionette:SetContext', {'value': 'chrome'})
            time.sleep(0.5)

        boxes = json.loads(content('const doc = document;\n' + CHK_ROWS.replace('@TOP@', '0')))
        show(boxes)
        time.sleep(1)
        content('document.querySelector("#ccss-chk input[data-l=focus]").focus({focusVisible: true}); return 1;')
        at('h hover')
        snap('page', False, 0)
        content('document.querySelector("#ccss-chk input[data-l=\'r focus\']").focus({focusVisible: true}); return 1;')
        at('h hover on')
        snap('page2', False, 0)
        for nm, key in (('press', 'h hover'), ('presson', 'h hover on')):
            at(key, down=True)
            snap(nm, False, 0)
            release()
        show(mn.js('const doc = w.document;\n' + CHK_ROWS.replace('@TOP@', '100')))
        time.sleep(1)
        snap('win', True, 100)
    finally:
        if saved is not None:
            newui_restore(a, saved)


def cmd_run(a):
    """Run any chrome JS (w = browser window, g = gBrowser, sleep(ms)), then --content-js in the page
    of the selected tab, then capture a screen rectangle (for trying a new scene). --pref name=value adds prefs for this run only (value as in user.js:
    true, 3, "text"); user.js and prefs.js are put back afterwards."""
    saved = None
    if a.pref:
        saved = newui_save(a)
        prof = os.path.join(V.WORK, 'profiles', f'fx{a.fx}')
        with open(os.path.join(prof, 'user.js'), 'a', encoding='utf-8') as f:
            for kv in a.pref:
                k, v = kv.split('=', 1)
                f.write(f'user_pref("{k}", {v});\n')
    try:
        start(a)
        if a.timeout:
            mn.send('WebDriver:SetTimeouts', {'script': a.timeout * 1000})
            mn.timeout(a.timeout + 10)
        time.sleep(2)
        show(mn.js('w.focus();\n' + a.js))
        if a.content_js:
            # the page of the selected tab (pages in a content process, such as the PDF viewer)
            mn.send('Marionette:SetContext', {'value': 'content'})
            try:
                show(mn.raw(a.content_js))
            finally:
                mn.send('Marionette:SetContext', {'value': 'chrome'})
        time.sleep(a.wait)
        V.save_zoom(out(a.name), a.x, a.y, a.w, a.h, a.scale)
    finally:
        if saved is not None:
            newui_restore(a, saved)


def cmd_compose(a):
    """One image with several captures stacked, each under its label.
    Item: "label|path[|x,y,w,h][|scale]" (the rectangle crops the capture; scale enlarges it)."""
    from PIL import Image, ImageDraw, ImageFont
    V.assert_outside_repo(a.out)
    parts = []
    for it in a.items:
        f = it.split('|')
        label, path = f[0], f[1]
        rect = [int(v) for v in f[2].split(',')] if len(f) > 2 and f[2] else None
        s = int(f[3]) if len(f) > 3 else 1
        with Image.open(path) as src:
            im = src.convert('RGB')
        if rect:
            x, y, w, h = rect
            im = im.crop((x, y, x + w, y + h))
        if s != 1:
            im = im.resize((im.width * s, im.height * s), Image.NEAREST)
        parts.append((label, im))
    label_h, pad = 34, 10
    W = max(im.width for _, im in parts) + 2 * pad
    H = pad + sum(label_h + im.height + pad for _, im in parts)
    o = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(o)
    try:
        font = ImageFont.truetype(r'C:\Windows\Fonts\YuGothB.ttc', 17)
    except OSError:
        font = ImageFont.load_default()
    y = pad
    for label, im in parts:
        d.text((pad, y + 5), label, fill='black', font=font)
        y += label_h
        o.paste(im, (pad, y))
        d.rectangle((pad - 1, y - 1, pad + im.width, y + im.height), outline=(192, 192, 192))
        y += im.height + pad
    o.save(a.out)
    print(a.out)


def cmd_reset(a):
    """Make the scene profile <work>\\profiles\\fx<fx> anew, with only tools/visual/user.js in it: run it
    before the next scenes when one left a theme, prefs or add-ons behind."""
    reset_profile(a.fx)


def reset_profile(fx):
    prof = os.path.join(V.WORK, 'profiles', f'fx{fx}')
    V.stop_fx()
    if os.path.isdir(prof):
        shutil.rmtree(prof)
    os.makedirs(prof)
    shutil.copy(os.path.join(V.HERE, 'user.js'), os.path.join(prof, 'user.js'))
    # one start to take in the bookmarks of policies.json: the last one arrives only at the next
    # start, and start() above needs all of them
    V.start_fx(fx, prof)
    mn = V.Marionette(tries=60)
    n = mn.js("""return (async () => {
  for (let i = 0; i < 100 && !w.gBrowserInit?.delayedStartupFinished; i++) await sleep(100);
@BMSORT@
  return kids.length;
})();""".replace('@BMSORT@', V.BM_SORT.replace('@UNTIL@', 'same < 6')))
    try:
        mn.js('w.setTimeout(() => Services.startup.quit(Ci.nsIAppStartup.eAttemptQuit), 200); return 1')
    except Exception:
        pass
    for _ in range(100):
        if not V.fx_running():
            break
        time.sleep(0.2)
    V.stop_fx()
    print('made anew:', prof, f'({n} bookmarks in the first start)')


SCENES = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scenes')
# between two measures of one start: close what a measure opened and go back to the 5 tabs of start()
SUITE_RESET = """w.focus();
for (const p of w.document.querySelectorAll('panel, menupopup')) if (p.state == 'open') try { p.hidePopup(); } catch (e) {}
try { w.gURLBar.view.close(); w.gURLBar.handleRevert(); w.gURLBar.blur(); } catch (e) {}
try { if (g.isFindBarInitialized()) g.getCachedFindBar().close(true); } catch (e) {}
while (g.tabs.length > 5) g.removeTab(g.tabs.at(-1), {animate: false});
g.selectedTab = g.tabs[2];
return g.tabs.length;"""


def cmd_suite(a):
    """Run the fixed measurements of scenes/suite.json for one CCSS revision. Measures with the same
    enable / disable / pref share one Firefox start. The scene profile is made anew first (as reset
    does), so that toolbars, history and prefs left by earlier runs do not change the values; pass
    --keep-profile to skip that. --pref name=value sets a pref for every start (a measure's own
    pref of the same name comes after it and wins). Writes <out>.json (results by measure) and the
    captures <work>/shots/<tag>-<measure>.png. user.js and prefs.js are put back afterwards."""
    with open(os.path.join(SCENES, 'suite.json'), encoding='utf-8') as f:
        ms = json.load(f)['measures']
    if a.only:
        names = {m['name'] for m in ms}
        bad = [n for n in a.only if n not in names]
        if bad:
            raise SystemExit(f'no such measure: {", ".join(bad)} (have: {", ".join(sorted(names))})')
        ms = [m for m in ms if m['name'] in a.only]
    groups = {}
    for m in ms:
        key = (tuple(m.get('enable', [])), tuple(m.get('disable', [])), tuple(a.pref) + tuple(m.get('pref', [])))
        groups.setdefault(key, []).append(m)
    results = {}
    if not a.keep_profile:
        reset_profile(a.fx)
    saved = newui_save(a)
    t0 = time.time()
    try:
        for (en, dis, prefs), group in groups.items():
            prof = os.path.join(V.WORK, 'profiles', f'fx{a.fx}')
            with open(os.path.join(prof, 'user.js'), 'wb') as f:
                f.write((saved.get('user.js') or b'') + ''.join(V.pref_line(kv) for kv in prefs).encode('utf-8'))
            a.enable, a.disable = list(en), list(dis)
            print(f'### start: enable={list(en)} disable={list(dis)} pref={list(prefs)}', flush=True)
            start(a)
            time.sleep(2)
            for m in group:
                with open(os.path.join(SCENES, m['js']), encoding='utf-8') as f:
                    js = f.read()
                try:
                    r = mn.js('w.focus();\n' + js)
                except Exception as e:  # one failing measure must not hide the others
                    r = {'error': str(e)}
                time.sleep(m.get('wait', 1))
                if m.get('rect'):
                    x, y, w, h, s = m['rect']
                    V.save_zoom(out(f'{a.tag}-{m["name"]}'), x, y, w, h, s)
                results[m['name']] = r
                print(f'{m["name"]}: {json.dumps(r, ensure_ascii=False)[:300]}', flush=True)
                mn.js(SUITE_RESET)
                time.sleep(1)
    finally:
        newui_restore(a, saved)
    V.assert_outside_repo(a.out)
    with open(a.out, 'w', encoding='utf-8') as f:
        json.dump({'fx': a.fx, 'rev': V.short_rev(a.rev), 'pref': a.pref, 'results': results}, f, ensure_ascii=False, indent=1)
    print(f'suite: {len(results)} measures in {len(groups)} starts, {round(time.time() - t0)} s -> {a.out}')


def flat(v, k=''):
    if isinstance(v, dict):
        for kk, vv in v.items():
            yield from flat(vv, f'{k}.{kk}' if k else kk)
    elif isinstance(v, list) and any(isinstance(x, (dict, list)) for x in v):
        for i, vv in enumerate(v):
            yield from flat(vv, f'{k}[{i}]')
    else:
        yield k, v


def cmd_suite_diff(a):
    """Print, per measure, only the values that differ between two suite results (A then B).
    The Firefox version (v) is left out. Exit 0 either way."""
    res = []
    for p in (a.a, a.b):
        with open(p, encoding='utf-8') as f:
            res.append(json.load(f)['results'])
    same = []
    for name in list(dict.fromkeys(list(res[0]) + list(res[1]))):
        fa, fb = dict(flat(res[0].get(name))), dict(flat(res[1].get(name)))
        d = [(k, fa.get(k), fb.get(k)) for k in dict.fromkeys(list(fa) + list(fb)) if k != 'v' and fa.get(k) != fb.get(k)]
        if not d:
            same.append(name)
            continue
        print(f'{name}: {len(d)} value(s) differ')
        for k, va, vb in d:
            print(f'  {k}: {json.dumps(va, ensure_ascii=False)} -> {json.dumps(vb, ensure_ascii=False)}')
    print('same:', ', '.join(same) if same else '(none)')


# ---------------------------------------------------------------- optcheck
# The theme switched to in each Firefox start: a built-in theme by its add-on id, or a folder of
# themes/ installed as a temporary add-on (a theme that sets [lwtheme]).
OPT_THEMES = {'default': 'default-theme@mozilla.org', 'dark': 'firefox-compact-dark@mozilla.org',
              'lwt-bright': 'themes/lwt-bright', 'lwt-dark': 'themes/lwt-dark'}
OPT_STATES = ('bookmarks', 'history', 'appmenu')
OPT_MIN_CONTRAST = 1.6   # text whose darkest or lightest pixel is this close to the background cannot be read
OPT_FIELD_SPLIT = (0.25, 0.5)  # relative luminance: below the first is dark, above the second light
OPT_SIZE_SLACK = 4       # px a navigation toolbar button may differ from the common button width


def opt_modules(rev):
    """The options of userChrome.css at rev: [(name, on by default, group)], in file order. name is
    folder/name (config/name for the color presets); group numbers the lists that userChrome.css marks
    "only use one option at a time" (None outside them)."""
    import re
    import subprocess
    t = subprocess.run([V.git(), '-C', V.REPO, 'show', f'{rev}:current/userChrome.css'], capture_output=True,
                       text=True, encoding='utf-8', check=True).stdout
    out, group, n = [], None, 0
    for line in t.splitlines():
        m = re.match(r'\s*(/\*\s*)?@import "\./((?:css/[^/"]+|config)/([^/"]+))\.css";', line)
        if m:
            path, name = m.group(2), m.group(3)
            if 'nova_classic' not in name:
                out.append(('config/' + name if path.startswith('config/') else path.split('/')[1] + '/' + name,
                            not m.group(1), group))
            continue
        if 'only use one option at a time' in line:
            n += 1
            group = n
        elif line.lstrip().startswith('/*') and '*/' not in line:
            group = None  # the next section
    return out


def opt_family(name):
    folder, base = name.split('/')
    return folder, '_'.join(base.split('_')[:2])


def opt_select(a):
    import subprocess
    allm = [m for m, on, _ in opt_modules(a.rev) if not on]
    picked = list(a.modules)
    if a.part:
        k, n = (int(x) for x in a.part.split('/'))
        picked += [m for i, m in enumerate(allm) if i % n == k % n]
    if a.changed:
        files = subprocess.run([V.git(), '-C', V.REPO, 'diff', '--name-only', a.changed, '--', 'current/css'],
                               capture_output=True, text=True, check=True).stdout.split()
        fams = {opt_family(f.split('/', 2)[2][:-4]) for f in files if f.endswith('.css')}
        picked += [m for m in allm if opt_family(m) in fams]
    return list(dict.fromkeys(picked))


def lum(c):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(c[0]) + 0.7152 * ch(c[1]) + 0.0722 * ch(c[2])


def ratio(l1, l2):
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


def dominant(img, rect):
    from collections import Counter
    x, y, w, h = rect
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(img.width, x + w), min(img.height, y + h)
    if x1 - x0 < 2 or y1 - y0 < 2:
        return None, []
    px = list(img.crop((x0, y0, x1, y1)).getdata())
    q = Counter((r >> 3, g >> 3, b >> 3) for r, g, b in px[:: max(1, len(px) // 4000)])
    k = q.most_common(1)[0][0]
    return (k[0] * 8 + 4, k[1] * 8 + 4, k[2] * 8 + 4), px


def opt_judge(r, img):
    """Problems of one state: text that cannot be read, a field of the other color scheme than its
    sidebar panel, a navigation toolbar button of another size than the others."""
    probs = []
    def over(a, b):
        return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]
    for t in r['texts']:
        if t['area'] == 'toolbox' and r['panel'] and over(t['rect'], r['panel']):
            continue  # under the open panel
        bg, px = dominant(img, t['rect'])
        if bg is None:
            continue
        lb = lum(bg)
        best = max(ratio(lum(p), lb) for p in px)
        if best < OPT_MIN_CONTRAST:
            probs.append({'kind': 'text', 'area': t['area'], 'what': t['what'], 'value': round(best, 2)})
    if r['fields'] and r['panel']:
        pbg, _ = dominant(img, r['panel'])
        if pbg is not None:
            lp = lum(pbg)
            for f in r['fields']:
                fbg, _ = dominant(img, f['rect'])
                if fbg is None:
                    continue
                lf = lum(fbg)
                lo, hi = OPT_FIELD_SPLIT
                if (lf < lo and lp > hi) or (lf > hi and lp < lo):
                    probs.append({'kind': 'scheme', 'area': 'sidebar', 'what': f['what'],
                                  'value': f'field {fbg} on panel {pbg}'})
    bs = [b for b in r['buttons'] if not b['text'] and not b['menu']]
    if len(bs) >= 3:
        from collections import Counter
        mw = Counter(b['w'] for b in bs).most_common(1)[0][0]
        for b in bs:
            if abs(b['w'] - mw) > OPT_SIZE_SLACK:
                probs.append({'kind': 'size', 'area': 'toolbox', 'what': '#' + b['id'],
                              'value': f"{b['w']}x{b['h']} (most buttons {mw} wide, toolbar {r['navbar']} high)"})
    return probs


def cmd_optcheck(a):
    """Turn on one option at a time and judge each one on its own, with no earlier version to
    compare with: with each theme of --themes (the default theme, the built-in Dark theme, a bright
    and a dark theme that set [lwtheme]) and each sidebar of --sidebar, the bookmarks and history
    sidebar panels and the app menu are opened; text that cannot be read (its pixels are no further
    than 1.6:1 from the background), an input field or card of the other color scheme than its sidebar
    panel, and a navigation toolbar button wider or narrower than the others are listed. A start with
    no option ('none') comes first; what it shows too is Firefox's or the shipped set's, and is left
    out of the list. Options: --modules, --part K/N (every N-th of the options that userChrome.css
    has off, starting at K), --changed <rev range> (the options of the same family as the files
    changed there). Writes <out> (JSON) and one sheet per option and sidebar (rows: themes, columns:
    the states) to <work>/shots/<tag>/."""
    from PIL import Image
    mods = opt_select(a)
    if not mods:
        raise SystemExit('no options picked (--modules, --part or --changed)')
    themes = a.themes.split(',')
    for t in themes:
        if t not in OPT_THEMES:
            raise SystemExit(f'unknown theme {t} (have: {", ".join(OPT_THEMES)})')
    sheets = os.path.join(V.SHOTS, a.tag)
    V.assert_outside_repo(sheets)
    os.makedirs(sheets, exist_ok=True)
    with open(os.path.join(SCENES, 'optcheck.js'), encoding='utf-8') as f:
        js = f.read()
    print(f'optcheck: {len(mods)} options x {len(a.sidebar.split(","))} sidebars x {len(themes)} themes', flush=True)
    opts = opt_modules(a.rev)
    groups = {x: gx for x, _, gx in opts}
    saved = newui_save(a)
    prof = os.path.join(V.WORK, 'profiles', f'fx{a.fx}')
    runs, t0 = [], time.time()
    # each option's results go to <out>.partial.jsonl as soon as it is done; a new start with the
    # same --out and --rev goes on after the options that are there
    V.assert_outside_repo(a.out)
    part = a.out + '.partial.jsonl'
    rev = V.short_rev(a.rev)
    done = set()
    if os.path.exists(part):
        with open(part, encoding='utf-8') as f:
            for line in f:
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue  # a line cut off by a stop
                if rec.get('rev') == rev:
                    runs.extend(rec['runs'])
                    done.add((rec['sidebar'], rec['option']))
        if done:
            print(f'optcheck: going on after {len(done)} option(s) in {part}', flush=True)
    try:
        for sb in a.sidebar.split(','):
            for m in ['none'] + mods:
                if (sb, m) in done:
                    continue
                mine = len(runs)
                with open(os.path.join(prof, 'user.js'), 'wb') as f:
                    f.write((saved.get('user.js') or b'') + ''.join(
                        V.pref_line(kv) for kv in a.pref + [f'sidebar.revamp={"true" if sb == "new" else "false"}']).encode('utf-8'))
                a.enable, a.disable = ([] if m == 'none' else [m]), []
                grp = groups.get(m)
                if grp is not None:  # "only use one option at a time": the one on by default goes off
                    a.disable = [x for x, on, gx in opts if on and gx == grp]
                print(f'### {m} ({sb} sidebar)', flush=True)
                start(a)
                time.sleep(2)
                cells = []
                for th in themes:
                    tid = OPT_THEMES[th]
                    if '/' in tid:
                        src = "AddonManager.installTemporaryAddon(new FileUtils.File(" + json.dumps(os.path.join(V.HERE, *tid.split('/'))) + "))"
                    else:
                        src = "AddonManager.getAddonByID(" + json.dumps(tid) + ").then(x => x.enable())"
                    mn.js("const {AddonManager}=ChromeUtils.importESModule('resource://gre/modules/AddonManager.sys.mjs');\nreturn " + src + ".then(() => 1);")
                    time.sleep(2.5)
                    for st in OPT_STATES:
                        try:
                            r = mn.js('w.focus();\n' + js.replace('@STATE@', st))
                        except Exception as e:  # one failing state must not hide the others
                            runs.append({'sidebar': sb, 'option': m, 'theme': th, 'state': st, 'error': str(e)})
                            cells.append(None)
                            continue
                        time.sleep(0.7)
                        dpr = r['dpr']
                        img = V.grab(0, 0, 1300 * dpr, 760 * dpr).convert('RGB')
                        probs = opt_judge(r, img)
                        runs.append({'sidebar': sb, 'option': m, 'theme': th, 'state': st, 'problems': probs,
                                     'texts': len(r['texts']), 'fields': len(r['fields']), 'buttons': len(r['buttons'])})
                        cells.append(img.resize((img.width // 2, img.height // 2)))
                    mn.js(SUITE_RESET)
                mn.js("const {AddonManager}=ChromeUtils.importESModule('resource://gre/modules/AddonManager.sys.mjs');\n"
                      "return AddonManager.getAddonByID('default-theme@mozilla.org').then(x => x.enable()).then(() => 1);")
                time.sleep(1)
                cw, ch = 650, 380
                sheet = Image.new('RGB', (cw * len(OPT_STATES), ch * len(themes)), 'white')
                for i, c in enumerate(cells):
                    if c is not None:
                        sheet.paste(c.crop((0, 0, cw, ch)), ((i % len(OPT_STATES)) * cw, (i // len(OPT_STATES)) * ch))
                sheet.save(os.path.join(sheets, f'{m.replace("/", "-")}-{sb}.png'))
                with open(part, 'a', encoding='utf-8') as f:
                    f.write(json.dumps({'rev': rev, 'sidebar': sb, 'option': m, 'runs': runs[mine:]}, ensure_ascii=False) + chr(10))
    finally:
        newui_restore(a, saved)
    # leave out what the start without an option shows too
    base = {(x['sidebar'], x['theme'], x['state'], p['kind'], p['what'])
            for x in runs if x['option'] == 'none' for p in x.get('problems', [])}
    found = 0
    for x in runs:
        if x['option'] == 'none':
            continue
        x['new'] = [p for p in x.get('problems', []) if (x['sidebar'], x['theme'], x['state'], p['kind'], p['what']) not in base]
        for p in x['new']:
            found += 1
            print(f"PROBLEM {x['option']} | {x['sidebar']} sidebar | {x['theme']} | {x['state']} | {p['kind']} {p['area']} {p['what']} = {p['value']}")
        if 'error' in x:
            found += 1
            print(f"ERROR {x['option']} | {x['sidebar']} sidebar | {x['theme']} | {x['state']} | {x['error'][:200]}")
    V.assert_outside_repo(a.out)
    with open(a.out, 'w', encoding='utf-8') as f:
        json.dump({'fx': a.fx, 'rev': V.short_rev(a.rev), 'options': mods, 'themes': themes, 'runs': runs}, f, ensure_ascii=False, indent=1)
    print(f'optcheck: {found} problem(s) in {len(mods)} options, {round(time.time() - t0)} s -> {a.out}, sheets in {sheets}')


# ---------------------------------------------------------------- arguments
ap = argparse.ArgumentParser(description='Capture a scene the fixed cases do not show. See docs/procedure/5-5-scene-style.ja.md.')
sub = ap.add_subparsers(dest='cmd', required=True)


def command(name, fn, ff=True):
    p = sub.add_parser(name, help=fn.__doc__.split('\n')[0], description=fn.__doc__)
    p.set_defaults(fn=fn)
    if ff:
        p.add_argument('--fx', default=os.environ.get('CCSS_FX'), required=not os.environ.get('CCSS_FX'),
                       help='Firefox version: <work>\\fx<fx>\\firefox.exe (default: CCSS_FX)')
        p.add_argument('--rev', default='master', help='CCSS revision (default: master)')
        p.add_argument('--name', required=True, help='file name of the capture (in <work>\\shots, without .png)')
        p.add_argument('--enable', nargs='+', action='extend', default=[], help='options to turn on (file names without .css; repeat the flag or list several)')
        p.add_argument('--disable', nargs='+', action='extend', default=[], help='options to turn off (repeat the flag or list several)')
    return p


p = command('tabdrag', cmd_tabdrag)
p.add_argument('--tab', type=int, default=3)
p.add_argument('--dx', type=int, default=-60)
p.add_argument('--multi', action='store_true')
p.add_argument('--probe', default='', help='chrome JS to run mid-drag; its result is printed')
p = command('tabs', cmd_tabs)
p.add_argument('--w', type=int, default=700)
p.add_argument('--h', type=int, default=30)
p = command('theme', cmd_theme)
p.add_argument('--theme', required=True, help='e.g. firefox-compact-dark@mozilla.org')
command('hdrtheme', cmd_hdrtheme)
p = command('newui', cmd_newui)
p.add_argument('--new-ui', action='store_true')
# the https page: any page that loads over https and does not redirect (2026-12-05: example.com
# was unreachable from the Windows 11 machine, its DNS answered 127.0.0.1)
p.add_argument('--https-url', default='https://www.mozilla.org/en-US/')
p = command('urlbarmenu', cmd_urlbarmenu)
p.add_argument('--query', default='rather-long')
p.add_argument('--row', type=int, default=2)
p.add_argument('--strip-old', action='store_true')
command('findbar', cmd_findbar)
command('addons', cmd_addons)
p = command('screenshots', cmd_screenshots)
p.add_argument('--https-url', default='https://www.mozilla.org/en-US/')
command('bmpanel', cmd_bmpanel)
p = command('checkboxes', cmd_checkboxes)
p.add_argument('--scale', type=int, nargs='+', default=[1, 6], help='drawing scales (default: 1 6)')
p.add_argument('--pref', action='append', default=[], help='name=value pref for this run only (repeat the flag)')
p = command('run', cmd_run)
p.add_argument('--disable-all', action='store_true', help='turn every option of userChrome.css off first (as the case bare)')
p.add_argument('--js', default='return 1')
p.add_argument('--content-js', default='', help='JS run after --js in the page of the selected tab; its result is printed')
p.add_argument('--timeout', type=int, default=0, help='seconds the script may run (default: 90 s for the script, 30 s for its reply)')
p.add_argument('--pref', action='append', default=[], help='name=value pref for this run only (repeat the flag)')
for k, v in (('x', 0), ('y', 0), ('w', 700), ('h', 30), ('scale', 3), ('wait', 1)):
    p.add_argument('--' + k, type=int, default=v)
p = command('reset', cmd_reset, ff=False)
p.add_argument('--fx', default=os.environ.get('CCSS_FX'), required=not os.environ.get('CCSS_FX'),
               help='Firefox version: the profile <work>\\profiles\\fx<fx> (default: CCSS_FX)')
p = command('compose', cmd_compose, ff=False)
p.add_argument('--out', required=True)
p.add_argument('items', nargs='+')

p = command('suite', cmd_suite, ff=False)
p.add_argument('--fx', default=os.environ.get('CCSS_FX'), required=not os.environ.get('CCSS_FX'),
               help='Firefox version: <work>\\fx<fx>\\firefox.exe (default: CCSS_FX)')
p.add_argument('--rev', default='master', help='CCSS revision (default: master)')
p.add_argument('--tag', required=True, help='prefix of the capture names, e.g. b or c')
p.add_argument('--out', required=True, help='results JSON (outside the repository)')
p.add_argument('--only', nargs='+', default=[], help='run only these measures')
p.add_argument('--keep-profile', action='store_true', help='use the scene profile as it is (default: make it anew first)')
p.add_argument('--pref', action='append', default=[], help='name=value pref for every start of this run (repeat the flag)')
p = command('optcheck', cmd_optcheck, ff=False)
p.add_argument('--fx', default=os.environ.get('CCSS_FX'), required=not os.environ.get('CCSS_FX'),
               help='Firefox version: <work>\\fx<fx>\\firefox.exe (default: CCSS_FX)')
p.add_argument('--rev', default='master', help='CCSS revision (default: master)')
p.add_argument('--tag', required=True, help='folder of the sheets under <work>/shots')
p.add_argument('--out', required=True, help='results JSON (outside the repository)')
p.add_argument('--modules', nargs='+', default=[], help='options to check (folder/name, e.g. generalui/sidebar_appearance_grey)')
p.add_argument('--part', default='', help='K/N: every N-th option that userChrome.css has off, starting at K')
p.add_argument('--changed', default='', help='rev range: also the options of the same family as the files changed there')
p.add_argument('--themes', default='default,dark,lwt-bright,lwt-dark', help='comma list of ' + ', '.join(OPT_THEMES))
p.add_argument('--sidebar', default='new', help='old, new or old,new (sidebar.revamp false / true)')
p.add_argument('--pref', action='append', default=[], help='name=value pref for every start (repeat the flag)')
p.set_defaults(enable=[], disable=[])
p = command('suite-diff', cmd_suite_diff, ff=False)
p.add_argument('a')
p.add_argument('b')

a = ap.parse_args()
if a.cmd not in ('compose', 'reset', 'suite-diff'):
    V.assert_outside_repo(V.SHOTS)
    os.makedirs(V.SHOTS, exist_ok=True)
a.fn(a)
