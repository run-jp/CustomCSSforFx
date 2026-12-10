# One case: fresh profile + CCSS at --rev with the case's options, start Firefox --fx, capture every scene.
# Output: <out-dir>\<scene>.png, <out-dir>\case.json. Run through shoot.py (one process per case).
import argparse
import json
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python -I leaves the script folder off sys.path
import cases  # noqa: E402
import vislib as V  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('--case', required=True)
ap.add_argument('--rev', required=True)
ap.add_argument('--fx', required=True)
ap.add_argument('--out-dir', required=True)
ap.add_argument('--template', default='', help='a profile made by --make-template for the same --fx and theme: '
                'copied instead of the 1st start')
ap.add_argument('--make-template', default='', metavar='DIR',
                help='only the 1st start (user.js, the case theme, test data, no CCSS) into DIR, then stop')
ap.add_argument('--https-url', default='https://www.mozilla.org/en-US/',
                help="scene securepage: a page over https with a valid certificate that does not redirect")
ap.add_argument('--pref', action='append', default=[], metavar='NAME=VALUE',
                help='a pref added to user.js for the whole case (repeat the flag); also part of the template check')
a = ap.parse_args()
user_js = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'user.js'), encoding='utf-8').read()
for pv in a.pref:
    user_js += '\n' + V.pref_line(pv)

V.assert_outside_repo(a.out_dir)
d = cases.get(a.case)
for pv in d.get('prefs', []):  # the case's own prefs (vertical tabs); part of the template check
    user_js += '\n' + V.pref_line(pv)
TEMPLATE_MARK = 'ccss-template.json'  # what the template was made with; checked before it is used
scenes = cases.scenes_of(d)
# Start from an empty folder: a PNG left from an earlier run must never stand in for a scene
# that fails now (compare.py would show the old image as "the same"). case.json is written
# last and lists the files this run wrote; without it the case counts as failed.
# It never deletes anything: a non-empty folder is refused (run on its own with a saved
# capture folder or its parent as --out-dir, emptying it deleted unrelated files; reviews of
# 2026-12-04). shoot.py empties the case folders of its own run before each attempt.
if os.path.isdir(a.out_dir) and os.listdir(a.out_dir):
    raise SystemExit(f'{a.out_dir} exists and is not empty: give an empty or new folder')
os.makedirs(a.out_dir, exist_ok=True)
written = []
prof = a.make_template or os.path.join(V.WORK, 'profiles', f'vis-fx{a.fx}')
want = {'fx': a.fx, 'theme': d.get('theme', ''),
        'user.js': user_js}
if a.make_template and os.path.isdir(prof) and os.listdir(prof) \
        and not os.path.isfile(os.path.join(prof, TEMPLATE_MARK)):
    # only an earlier template (it has the mark) is replaced; any other folder is left alone
    raise SystemExit(f'{prof} exists, is not empty and is not a template made by --make-template: give a new folder')
V.stop_fx()
if os.path.exists(prof):
    shutil.rmtree(prof)
if a.template:
    # the 1st start is the same for every case of one theme: copy a profile that had it
    try:
        with open(os.path.join(a.template, TEMPLATE_MARK), encoding='utf-8') as f:
            got = json.load(f)
    except (OSError, ValueError):
        got = None
    if got != want:
        raise SystemExit(f'{a.template} is not a template for Firefox {a.fx} with theme "{want["theme"]}" and this user.js')
    shutil.copytree(a.template, prof)
    os.remove(os.path.join(prof, TEMPLATE_MARK))
else:
    os.makedirs(prof)
    with open(os.path.join(prof, 'user.js'), 'w', encoding='utf-8', newline='') as f:
        f.write(user_js)
    # the theme is chosen before the first start (switching it in a running window left the bookmarks toolbar half drawn)
    if d.get('theme'):
        with open(os.path.join(prof, 'user.js'), 'a', encoding='utf-8') as f:
            f.write(f'\nuser_pref("extensions.activeThemeID", "{d["theme"]}");\n')
if not a.make_template:
    log = V.install_ccss(a.rev, prof, enable=d.get('enable', []), disable=d.get('disable', []),
                         disable_all=d.get('disable_all', False))
    print('\n'.join(log), flush=True)

tabs = d.get('tabs', 5)
menubar = 'true' if d.get('menubar') else 'false'

BM_STABLE = V.BM_SORT.replace('@UNTIL@', 'same < 6')
BM_ALL = V.BM_SORT.replace('@UNTIL@', f'kids.length < {V.BOOKMARKS}')

# 1st start: put the data in the profile (history, bookmark order), then quit cleanly.
# Capturing in the same session gave a half-drawn bookmarks toolbar now and then.
def first_start():
    global mn
    V.start_fx(a.fx, prof)
    mn = V.Marionette()
    prep = mn.js(r"""
    return (async () => {
      for (let i = 0; i < 100 && !w.gBrowserInit?.delayedStartupFinished; i++) await sleep(100);
    @BMSORT@
      // history for the address bar results (fixed titles and urls)
      const pages = [];
      for (let i = 1; i <= 8; i++) pages.push({url: 'https://example.org/visual-check/page-' + i, title: 'Visual check page ' + i + ' - a rather long title to see how the row cuts it', visits: [{date: new Date(Date.now() - i * 3600e3)}]});
      await PlacesUtils.history.insertMany(pages);
      return {bookmarks: kids.length};
    })();
    """.replace('@BMSORT@', BM_STABLE))
    print('prep:', json.dumps(prep), flush=True)
    try:
        mn.js('w.setTimeout(() => Services.startup.quit(Ci.nsIAppStartup.eAttemptQuit), 200); return 1')
    except Exception:
        pass
    for _ in range(100):
        if not V.fx_running():
            break
        time.sleep(0.2)
    V.stop_fx()


if not a.template:
    first_start()

if a.make_template:
    with open(os.path.join(prof, TEMPLATE_MARK), 'w', encoding='utf-8') as f:
        json.dump(want, f, ensure_ascii=False)
    print(f'template {prof} done', flush=True)
    sys.exit(0)


# 2nd start: lay out the window and capture.
V.start_fx(a.fx, prof)
mn = V.Marionette()
setup = mn.js(r"""
return (async () => {
  for (let i = 0; i < 100 && !w.gBrowserInit?.delayedStartupFinished; i++) await sleep(100);
@BMSORT@
  w.moveTo(0, 0); w.resizeTo(1300, 760);
  // (not about:robots, about:credits or about:rights: their tab icons are animated)
  const urls = ['about:mozilla','about:logo','about:license','about:about','about:buildconfig'];
  const first = g.tabs[0];
  for (let i = 0; i < @TABS@; i++) g.addTrustedTab(urls[i % urls.length]);
  g.removeTab(first);
  for (let i = 0; i < 2; i++) g.pinTab(g.tabs[i]);
  g.selectedTab = g.tabs[2];
  w.setToolbarVisibility(w.document.getElementById('toolbar-menubar'), @MENUBAR@, false);
  // Marionette stripes the address bar while under remote control; drop that so CCSS colors show
  w.document.documentElement.removeAttribute('remotecontrol');
  const items = w.document.getElementById('PlacesToolbarItems');
  for (let i = 0; i < 50 && items.children.length < kids.length; i++) await sleep(100);
  await sleep(2500);
  const {AddonManager} = ChromeUtils.importESModule('resource://gre/modules/AddonManager.sys.mjs');
  const theme = (await AddonManager.getAddonsByTypes(['theme'])).filter(a => a.isActive).map(a => a.id).join();
  const chev = w.document.getElementById('PlacesChevron');
  return {bookmarks: items.children.length, chevron: !!chev && !chev.collapsed, theme, dpr: w.devicePixelRatio, tabs: g.tabs.length, version: Services.appinfo.version};
})();
""".replace('@BMSORT@', BM_ALL).replace('@TABS@', str(tabs)).replace('@MENUBAR@', menubar))
print('setup:', json.dumps(setup), flush=True)
# the test data must be there before anything is captured: all bookmarks of policies.json on
# the toolbar (review, 2026-12-05: a partial load still captured and compared). Whether they
# overflow it (chevron) depends on the case (bookmarks_toolbar_multiple_lines wraps them), so
# it is only printed above; the screens show it.
if setup['bookmarks'] != V.BOOKMARKS:
    V.stop_fx()
    raise SystemExit(f"bookmarks toolbar not ready: {setup['bookmarks']} of {V.BOOKMARKS} bookmarks")
dpr = float(setup['dpr'])


def win_rect():
    r = mn.js('return [w.screenX, w.screenY, w.outerWidth, w.outerHeight, '
              'w.document.getElementById("navigator-toolbox").getBoundingClientRect().bottom, w.mozInnerScreenY - w.screenY];')
    return dict(x=round(r[0] * dpr), y=round(r[1] * dpr), w=round(r[2] * dpr), h=round(r[3] * dpr),
                toolbox=round((r[4] + r[5]) * dpr))


def shot(scene):
    # a feature callout, if one shows up anyway, would cover the tab strip
    mn.js('w.document.querySelectorAll("#feature-callout").forEach(e => e.remove()); return 1')
    V.hide_cursor()
    time.sleep(0.7)
    r = win_rect()
    p = os.path.join(a.out_dir, f'{scene}.png')
    h = min(r['h'], r['toolbox'] + 4) if scene in ('toolbox', 'securepage') else r['h']
    V.save_rect(p, r['x'], r['y'], r['w'], h)
    written.append(f'{scene}.png')


def screen_point(expr):
    # round(), not int(): same as the [int] cast of the PowerShell version (round half to even); a 1 px move shifts the whole menu
    # expr: JS returning an element; gives its centre in screen pixels
    r = mn.js(f'const e=({expr}); const q=e.getBoundingClientRect(); '
              'return [w.mozInnerScreenX+q.x+q.width/2, w.mozInnerScreenY+q.y+q.height/2];')
    return round(r[0] * dpr), round(r[1] * dpr)


def must_open(state, what):
    # a menu that did not open (or closed again) must not pass as a capture of it: raise, so
    # the scene loop records the scene as failed and removes its images (review, 2026-12-05:
    # popup_wait() returned the state and nobody looked at it)
    if state != 'open':
        raise RuntimeError(f'{what} did not open (state {state})')


def popup_wait(menu_id):
    return must_open(mn.js('return (async()=>{ const m=w.document.getElementById("' + menu_id + '"); '
                 'for (let i=0;i<50 && m.state!="open";i++) await sleep(100); return m.state; })();'), menu_id)


MENUBAR_OFF = "w.setToolbarVisibility(w.document.getElementById('toolbar-menubar'), " + menubar + ", false);"


def scene_appmenu(s):
    # the close runs on failure too, so a half-open menu does not spoil the next scenes
    try:
        must_open(mn.js('return (async()=>{ w.PanelUI.show(); for (let i=0;i<50 && w.PanelUI.panel.state!="open";i++) await sleep(100); return w.PanelUI.panel.state; })();'), 'app menu')
        shot(s)
    finally:
        mn.js('w.PanelUI.hide(); return 1')


def scene_urlbar(s):
    mn.js(r"""
return (async()=>{
  w.gURLBar.focus(); w.gURLBar.search('visual');
  for (let i=0;i<50 && !(w.gURLBar.view.isOpen && w.document.querySelectorAll('.urlbarView-row:not([hidden])').length>3);i++) await sleep(100);
  // results arrive in more than one batch: wait for the query to finish and the row count to settle
  try { await w.gURLBar.lastQueryContextPromise; } catch (e) {}
  let n = -1;
  for (let i=0;i<30;i++) { const m = w.document.querySelectorAll('.urlbarView-row:not([hidden])').length; if (m == n) break; n = m; await sleep(250); }
  w.gURLBar.view.selectedRowIndex = 1; await sleep(300);
  // the search button can fall back to the magnifier while the results open: have it take the
  // default engine's icon again
""" + V.SEARCH_ICON + r"""
  // a run whose profile template never got the icon showed the magnifier in every case: fail the
  // capture instead of comparing it
  const btn = w.gURLBar.querySelector('.searchmode-switcher');
  const shown = () => !btn || btn.hasAttribute('iconsrc') || btn.hasAttribute('wordmark');
  for (let i = 0; i < 100 && !shown(); i++) { await w.gURLBar.searchModeSwitcher?.updateSearchIcon(); await sleep(200); }
  if (!shown()) throw new Error('the search button shows no engine icon: capture not comparable');
  return 1; })();
""")
    shot(s)
    mn.js('w.gURLBar.view.close(); w.gURLBar.handleRevert(); g.selectedBrowser.focus(); return 1')


def scene_pagecontext(s):
    x, y = screen_point('g.selectedBrowser')
    V.right_click(x - 300, y - 100)
    try:
        popup_wait('contentAreaContextMenu')
        shot(s)
    finally:
        mn.js('w.document.getElementById("contentAreaContextMenu").hidePopup(); return 1')


def scene_tabcontext(s):
    x, y = screen_point('g.tabs[3]')
    V.right_click(x, y)
    try:
        popup_wait('tabContextMenu')
        shot(s)
    finally:
        mn.js('w.document.getElementById("tabContextMenu").hidePopup(); return 1')


def open_menubar_menu(menu_id, extra_wait):
    must_open(mn.js(r"""
return (async()=>{
  w.setToolbarVisibility(w.document.getElementById('toolbar-menubar'), true, false); await sleep(400);
  const m = w.document.getElementById('@ID@'); m.openMenu(true);
  for (let i=0;i<50 && m.menupopup.state!='open';i++) await sleep(100);
  @WAIT@return m.menupopup.state; })();
""".replace('@ID@', menu_id).replace('@WAIT@', f'await sleep({extra_wait}); ' if extra_wait else '')), menu_id)


def scene_menubar(s):
    try:
        open_menubar_menu('view-menu', 0)
        shot(s)
    finally:
        mn.js("w.document.getElementById('view-menu').openMenu(false); " + MENUBAR_OFF + " return 1")


def scene_bmmenu(s):
    # the Bookmarks menu from the menu bar: folder and item icons (Firefox 143 moved menu icons to .menu-icon)
    try:
        open_menubar_menu('bookmarksMenu', 500)
        shot(s)
    finally:
        mn.js("w.document.getElementById('bookmarksMenu').openMenu(false); " + MENUBAR_OFF + " return 1")


def scene_appmenusub(s):
    # subviews of the app menu (the hamburger panel): bookmarks, history, more tools
    # the subview itself must be shown, not just the panel: a click that did not switch views would
    # save the main menu as the subview (review, 2026-12-05)
    for name, button, view in (('appmenu-bookmarks', 'appMenu-bookmarks-button', 'PanelUI-bookmarks'),
                               ('appmenu-history', 'appMenu-history-button', 'PanelUI-history'),
                               ('appmenu-moretools', 'appMenu-more-button2', 'appmenu-moreTools')):
        try:
            must_open(mn.js(r"""
return (async()=>{
  w.PanelUI.show(); for (let i=0;i<50 && w.PanelUI.panel.state!='open';i++) await sleep(100);
  if (w.PanelUI.panel.state!='open') return w.PanelUI.panel.state;
  await sleep(300); w.document.getElementById('@BTN@').click();
  const shown = () => { const v = w.document.getElementById('@VIEW@'); const m = w.document.getElementById('appMenu-mainView');
    return v && v.hasAttribute('visible') && !(m && m.hasAttribute('visible')); };
  for (let i=0;i<50 && !shown();i++) await sleep(100);
  if (!shown()) return 'subview @VIEW@ not shown';
  await sleep(800); return w.PanelUI.panel.state; })();
""".replace('@BTN@', button).replace('@VIEW@', view)), 'app menu subview ' + name)
            shot(name)
        finally:
            mn.js('return (async()=>{ w.PanelUI.hide(); await sleep(500); return 1; })();')


def scene_bmfolders(s):
    # a folder (with a subfolder, items and a separator) at the start of the bookmarks toolbar:
    # its toolbar button, its drop-down, and the Bookmarks menu > Bookmarks Toolbar submenu. Removed afterwards.
    try:
        must_open(mn.js(r"""
return (async()=>{
  const {PlacesUtils} = ChromeUtils.importESModule('resource://gre/modules/PlacesUtils.sys.mjs');
  const BM = PlacesUtils.bookmarks;
  const f = await BM.insert({parentGuid: BM.toolbarGuid, index: 0, type: BM.TYPE_FOLDER, title: 'Folder A'});
  const s = await BM.insert({parentGuid: f.guid, type: BM.TYPE_FOLDER, title: 'Subfolder'});
  await BM.insert({parentGuid: s.guid, url: 'https://example.org/visual-check/inner', title: 'Inner item'});
  await BM.insert({parentGuid: f.guid, url: 'https://example.org/visual-check/b', title: 'Item B'});
  await BM.insert({parentGuid: f.guid, type: BM.TYPE_SEPARATOR});
  await BM.insert({parentGuid: f.guid, url: 'https://example.org/visual-check/c', title: 'Item C'});
  w._bmfolder = f.guid;
  await sleep(1500);
  const b = w.document.querySelector('#PlacesToolbarItems > toolbarbutton[container]');
  b.open = true; for (let i=0;i<50 && b.menupopup?.state!='open';i++) await sleep(100);
  await sleep(500); return b.menupopup?.state; })();
"""), 'bookmarks toolbar folder')
        shot('bmfolder-toolbar')
        must_open(mn.js(r"""
return (async()=>{
  w.document.querySelector('#PlacesToolbarItems > toolbarbutton[container]').open = false; await sleep(400);
  w.setToolbarVisibility(w.document.getElementById('toolbar-menubar'), true, false); await sleep(400);
  const m = w.document.getElementById('bookmarksMenu'); m.openMenu(true);
  for (let i=0;i<50 && m.menupopup.state!='open';i++) await sleep(100);
  await sleep(400);
  const t = w.document.getElementById('bookmarksToolbarFolderMenu'); t.openMenu(true);
  for (let i=0;i<50 && t.menupopup.state!='open';i++) await sleep(100);
  await sleep(600); return m.menupopup.state=='open' ? t.menupopup.state : 'bookmarksMenu ' + m.menupopup.state; })();
"""), 'Bookmarks menu > Bookmarks Toolbar')
        shot('bmmenu-toolbarsub')
    finally:
        cleanup_bmfolder()


def cleanup_bmfolder():
    mn.js(r"""
return (async()=>{
  w.document.getElementById('bookmarksMenu').openMenu(false);
  const b = w.document.querySelector('#PlacesToolbarItems > toolbarbutton[container]'); if (b) b.open = false;
  @MENUBAR_OFF@
  const {PlacesUtils} = ChromeUtils.importESModule('resource://gre/modules/PlacesUtils.sys.mjs');
  if (w._bmfolder) await PlacesUtils.bookmarks.remove(w._bmfolder); w._bmfolder = null; await sleep(800); return 1; })();
""".replace('@MENUBAR_OFF@', MENUBAR_OFF))


def scene_sidebar(s):
    mn.js(r"""
return (async()=>{
  await w.SidebarController.show('viewBookmarksSidebar');
  const f = await g.getFindBar(); f.open(); f._findField.value = 'robot';
  await sleep(800); g.selectedBrowser.focus(); // no caret in the captures
  await sleep(400); return 1; })();
""")
    shot(s)
    mn.js('return (async()=>{ w.SidebarController.hide(); (await g.getFindBar()).close(true); await sleep(300); return 1; })();')


def scene_aboutpages(s):
    for pg in ('preferences', 'addons'):
        mn.js("return (async()=>{ g.selectedTab = g.addTrustedTab('about:" + pg + "'); await sleep(4000); return 1; })();")
        shot(f'about-{pg}')
        mn.js('g.removeTab(g.selectedTab); return 1')


def scene_securepage(s):
    # the address bar of a page whose certificate Firefox trusts: the trust icon (padlock) and the
    # identity box get the classes of a secure page (secure, verifiedDomain) only there; the pages
    # of the other scenes are error pages
    r = mn.js("""return (async()=>{
  const want = Services.io.newURI(@URL@).spec;
  g.selectedTab = g.addTrustedTab(@URL@);
  const b = g.selectedBrowser;
  for (let i = 0; i < 200; i++) {
    await sleep(100);
    if (!b.webProgress.isLoadingDocument && b.documentURI && b.documentURI.spec == want) break;
  }
  await sleep(1500);
  const d = w.document;
  return { doc: b.documentURI ? b.documentURI.spec : '', want,
           trust: (d.getElementById('trust-icon-container') || {}).className,
           identity: d.getElementById('identity-box').className };
})();""".replace('@URL@', json.dumps(a.https_url)))
    try:
        if r['doc'] != r['want'] or 'verifiedDomain' not in r['identity'].split()                 or (r['trust'] is not None and 'secure' not in r['trust'].split()):
            raise RuntimeError(f'{a.https_url} is not shown as a secure page: {json.dumps(r)}')
        mn.js('g.selectedBrowser.focus(); return 1')
        shot(s)
    finally:
        mn.js('if (g.tabs.length > @TABS@) g.removeTab(g.selectedTab); return 1'.replace('@TABS@', str(tabs)))


SCENES = {
    'toolbox': shot, 'window': shot, 'appmenu': scene_appmenu, 'urlbar': scene_urlbar,
    'pagecontext': scene_pagecontext, 'tabcontext': scene_tabcontext, 'menubar': scene_menubar,
    'bmmenu': scene_bmmenu, 'appmenusub': scene_appmenusub, 'bmfolders': scene_bmfolders,
    'sidebar': scene_sidebar, 'aboutpages': scene_aboutpages, 'securepage': scene_securepage,
}

done, failed = [], []
for scene in scenes:
    mark = len(written)
    try:
        mn.js('w.focus(); g.selectedTab = g.tabs[2]; return 1')
        if scene not in SCENES:
            raise ValueError(f'unknown scene {scene}')
        SCENES[scene](scene)
        done.append(scene)
    except Exception as e:  # one broken scene must not stop the others
        print(f'scene {scene} failed: {e}', flush=True)
        failed.append(scene)
        for f in written[mark:]:  # a half-done scene leaves no image behind
            try:
                os.remove(os.path.join(a.out_dir, f))
            except OSError:
                pass
        del written[mark:]
        try:
            V.esc()
        except Exception:
            pass

meta = dict(case=a.case, why=d['why'], rev=a.rev, commit=V.short_rev(a.rev), firefox=setup['version'], options=log,
            scenes=done, failed=failed, files=written, time=time.strftime('%Y-%m-%dT%H:%M:%S'))
# written to a temporary name and then renamed, so that a run stopped while writing leaves no
# half-written case.json (review, 2026-12-05: shoot.py stopped on a JSONDecodeError)
cj = os.path.join(a.out_dir, 'case.json')
with open(cj + '.tmp', 'w', encoding='utf-8') as f:
    json.dump(meta, f, ensure_ascii=False, indent=2)
os.replace(cj + '.tmp', cj)
V.stop_fx()
print(f'case {a.case} done: {len(done)} scenes, failed: {",".join(failed)}', flush=True)
