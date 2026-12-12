# usage: python3 -I tools/visual/beaten_scan.py --fx <install name> --rev <revision> --out <file> [--pdf <PDF file>] [--script control_scan.js] [--only <part>] [--dark] [--vertical] [--disable-all]
#
# Runs beaten_scan.js in Firefox: the declarations of the nova_classic_* modules that beat a more
# specific rule of Firefox, in the browser window, the separate windows, the about: pages, the dialogs of the settings
# and the PDF viewer (--pdf, a local file). Each line: elements, states, one element, the module's
# rule and value, Firefox's rule and value. A line is a fault when Firefox's value is the look
# without Nova; it is not one when the module gives a value of the baseline version on purpose
# (pxkeep.py, syscolors.py, the rules of nova_classic_*_extra.css).
# --script control_scan.js: records the states of the controls instead (see control_compare.py).
import argparse, os, pathlib, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vislib as V

PAGES = ['about:preferences', 'about:preferences#privacy', 'about:preferences#sync', 'about:preferences#containers', 'about:addons',
         'about:logins', 'about:config', 'about:privatebrowsing', 'about:newtab', 'about:downloads',
         'about:support', 'about:processes', 'about:protections', 'about:profiles', 'about:sessionrestore',
         'about:policies', 'about:translations', 'about:tabcrashed', 'about:neterror?e=dnsNotFound&u=http%3A//x.invalid/',
         'about:certerror?e=nssBadCert&u=https%3A//x.invalid/', 'about:crashes', 'about:welcomeback',
         'about:webrtc', 'about:memory', 'about:networking', 'about:serviceworkers', 'about:studies', 'about:license', 'about:firefoxview', 'about:firefoxview#history', 'about:firefoxview#recentlyclosed']
DIALOGS = ['applicationManager', 'browserLanguages', 'colors', 'connection', 'containers', 'dohExceptions', 'fonts', 'languages',
           'permissions', 'selectBookmark', 'siteContainer', 'siteDataRemoveSelected', 'siteDataSettings', 'sitePermissions',
           'syncChooseWhatToSync', 'translations', 'vpnSiteRule']
# separate windows: [address, argument]
WINDOWS = [['chrome://browser/content/places/places.xhtml', 'null'], ['chrome://browser/content/aboutDialog.xhtml', 'null'],
           ['chrome://browser/content/pageinfo/pageInfo.xhtml', '{initialTab: "permTab"}'],
           ['chrome://browser/content/places/bookmarkProperties.xhtml', '{action: "add", type: "bookmark", uri: Services.io.newURI("https://example.org/"), title: "x"}'],
           ['chrome://browser/content/sanitize_v2.xhtml', '{mode: "sanitizeOnShutdown"}'],
           ['chrome://mozapps/content/downloads/unknownContentType.xhtml', 'null'],
           ['chrome://global/content/pictureinpicture/player.xhtml', 'null'],
           ['chrome://browser/content/webrtcIndicator.xhtml', 'null'],
           ['chrome://browser/content/migration/migration-dialog-window.html', '{}']]
OPEN = """return (async () => { const sp = Services.scriptSecurityManager.getSystemPrincipal();
 const t = g.addTab(%r, {triggeringPrincipal: sp}); const old = g.selectedTab; g.selectedTab = t; await sleep(%d); return t.linkedBrowser.currentURI.spec; })();"""
DIALOG = """return (async () => { const cw = g.selectedBrowser.contentWindow; const n = %r; let arg;
 if (n == 'permissions') arg = {blockVisible: true, sessionVisible: true, allowVisible: true, prefilledHost: '', permissionType: 'cookie'};
 if (n == 'sitePermissions') arg = {permissionType: 'camera'};
 if (n == 'containers') { const C = ChromeUtils.importESModule('moz-src:///toolkit/components/contextualidentity/ContextualIdentityService.sys.mjs').ContextualIdentityService; const id = C.getPublicIdentityFromId(1); id.name = C.getUserContextLabel(1); arg = {userContextId: 1, identity: id}; }
 cw.gSubDialog.open('chrome://browser/content/preferences/dialogs/' + n + '.xhtml', {features: 'resizable=yes'}, arg); await sleep(2500);
 return !!cw.gSubDialog._topDialog; })();"""
CLOSE = "return (async () => { const s = g.selectedBrowser.contentWindow.gSubDialog; if (s._topDialog) s._topDialog.close(); await sleep(600); return 1; })();"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fx', required=True)
    ap.add_argument('--rev', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--pdf')
    ap.add_argument('--dark', action='store_true', help='with the dark color scheme of the system')
    ap.add_argument('--disable-all', action='store_true', help='all options off')
    ap.add_argument('--vertical', action='store_true', help='with vertical tabs')
    ap.add_argument('--only', help='only the parts whose name contains this text (window, separate, dialog, private, an address)')
    ap.add_argument('--script', default='beaten_scan.js')
    a = ap.parse_args()
    V.assert_outside_repo(a.out)
    js = pathlib.Path(__file__).with_name(a.script).read_text(encoding='utf-8')
    prof = os.path.join(V.WORK, 'profiles', f'fx{a.fx}')
    V.stop_fx()
    time.sleep(1)
    V.install_ccss(a.rev, prof, disable_all=a.disable_all)
    V.start_fx(a.fx, prof)
    mn = V.Marionette(tries=60, recv_timeout=400)
    mn.send('WebDriver:SetTimeouts', {'script': 390000})
    time.sleep(6)
    if a.dark:
        mn.js("Services.prefs.setIntPref('ui.systemUsesDarkTheme', 1); return (async () => { await sleep(2000); return 1; })();")
    if a.vertical:
        mn.js("Services.prefs.setBoolPref('sidebar.revamp', true); Services.prefs.setBoolPref('sidebar.verticalTabs', true); return (async () => { await sleep(3000); return 1; })();")
    seen, total = {}, 0

    def to_front_tab(url):
        # content scripts run in Marionette's current window handle, not in the selected tab
        mn.send('Marionette:SetContext', {'value': 'content'})
        for h in mn.send('WebDriver:GetWindowHandles', {})[3]:
            mn.send('WebDriver:SwitchToWindow', {'handle': h, 'focus': False})
            r = mn.send('WebDriver:ExecuteScript', {'script': 'return [document.visibilityState, document.documentURI];', 'args': [], 'sandbox': 'system'})
            v = (r[3] or {}).get('value') or ['', '']
            if v[0] == 'visible' and v[1].split('#')[0].split('?')[0] == url.split('#')[0].split('?')[0]:
                return True
        return False

    def scan(name, content, url=None, find='Services.wm.getMostRecentWindow("navigator:browser")'):
        nonlocal total
        if content and not to_front_tab(url):
            mn.send('Marionette:SetContext', {'value': 'chrome'})
            f.write(f'## {name}: FAILED tab not found\n')
            return
        mn.send('Marionette:SetContext', {'value': 'content' if content else 'chrome'})
        try:
            r = mn.send('WebDriver:ExecuteScript', {'script': js if content else js.replace('walk(document);', f'walk(({find}).document);'),
                                                    'args': [], 'sandbox': 'system'})
        finally:
            mn.send('Marionette:SetContext', {'value': 'chrome'})
        if r[2]:
            f.write(f'## {name}: FAILED {str(r[2].get("message"))[:200]}\n')
            return
        lines = (r[3] or {}).get('value') or []
        new = lines
        if a.script == 'beaten_scan.js': # a rule met on an earlier page is not listed again
            new = [x for x in lines if x.split(' | ', 3)[3] not in seen]
            for x in lines:
                seen.setdefault(x.split(' | ', 3)[3], name)
        total += len(new)
        f.write(f'## {name}: {len(lines)} lines, {len(new)} new\n' + ''.join(x + '\n' for x in new))
        f.flush()

    with open(a.out, 'w', encoding='utf-8') as f:
        want = lambda name: not a.only or a.only in name
        if want('window'):
            scan('window', False)
        for u, arg in WINDOWS:
            name = 'separate ' + u.rsplit('/', 1)[1]
            if not want(name):
                continue
            find = f'[...Services.ww.getWindowEnumerator()].find(x => x.location.href == {u!r})'
            mn.js(f"return (async () => {{ w.openDialog({u!r}, '', 'chrome,dialog=no,resizable,centerscreen', {arg}); await sleep(2500); return 1; }})();")
            scan(name, False, find=find)
            mn.js(f"return (async () => {{ const x = {find}; if (x) x.close(); await sleep(500); return 1; }})();")
        for u in PAGES + ([pathlib.Path(a.pdf).resolve().as_uri()] if a.pdf else []):
            if not want(u) and not (u == 'about:preferences' and a.only == 'dialog'):
                continue
            mn.js(OPEN % (u, 4000))
            scan(u, True, u)
            if u == 'about:preferences':
                for d in DIALOGS:
                    if mn.js(DIALOG % d):
                        scan('dialog ' + d, True, u)
                    else:
                        f.write(f'## dialog {d}: FAILED to open\n')
                    mn.js(CLOSE)
        # the page of a private window
        if want('private window'):
            mn.js("return (async () => { w.OpenBrowserWindow({private: true}); await sleep(15000); return 1; })();")
            scan('private window', True, 'about:privatebrowsing')
        if a.dark:
            mn.js("Services.prefs.clearUserPref('ui.systemUsesDarkTheme'); return 1;")
        if a.vertical:
            mn.js("Services.prefs.clearUserPref('sidebar.verticalTabs'); Services.prefs.clearUserPref('sidebar.revamp'); return (async () => { await sleep(1000); return 1; })();")
        f.write(f'done: {total} lines\n')
    V.stop_fx()


main()
