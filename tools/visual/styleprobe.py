# Records computed styles in Firefox on Windows 11 (procedure: 計算済みスタイルの比較).
#   probe:   python3 -I tools/visual/styleprobe.py probe --fx 150 --rev master [--ccss [--case NAME]] [--pref name=value ...] --out <file.json> [--replace]
#   compare: python3 -I tools/visual/styleprobe.py compare <old.json> <new.json> [--sizes] [--hidden]
# probe starts Firefox --fx with a fresh profile (tools/visual/user.js, Firefox's own defaults
# otherwise), five tabs, and, with --ccss, CustomCSSforFx at --rev with its default options, or with the
# options and theme of a case of cases.py (--case: the option sets of the screen check). For every
# #id and .class that CustomCSSforFx at --rev names, it records in the browser window: how many elements
# match, and for the first three: tag, whether it is rendered (checkVisibility), the computed
# values of LAYOUT_PROPS and the rounded size. Firefox resolves the cascade, nesting, @layer,
# -moz-pref() and the platform itself, so nothing here has to be modelled. --pref adds prefs to the
# profile (value as in user.js), e.g. browser.nova.enabled=false to compare Nova off with Nova on (unlike cssdiff.py,
# propdiff.py, prefdiff_parse.py, which are kept to find candidates; see procedure: 確認方法).
# compare reports shared identifiers, identifiers recorded on only one side, query errors,
# and changes in match counts, visibility, tags and computed values. It pairs up to three
# elements per identifier in DOM order. With --sizes it also reports size changes.
# Limits: only the main browser window as it is after startup. Elements of a popup or panel
# that is closed are in the DOM but not rendered (visible false on both sides); elements that
# Firefox creates only when a panel opens, and about: pages, are not probed.
import argparse
import json
import os
import re
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python -I leaves the script folder off sys.path

LAYOUT_PROPS = ['display', 'position', 'visibility', 'float', 'overflow-x', 'overflow-y',
                'box-sizing', 'flex-direction', 'flex-wrap', 'order', 'z-index', 'contain',
                '-moz-box-ordinal-group', 'grid-template-columns', 'grid-template-rows']
PER_SEL = 3
# the bookmarks toolbar keeps changing after startup (its items, the overflow chevron, even its
# height): two probes of the same build differed there, so compare lists them apart
TIMING = {'#PlacesChevron', '#PlacesToolbarItems', '#PlacesToolbar'}


def identifiers(chrome):
    ids = set()
    for d, _, fs in os.walk(chrome):
        for f in fs:
            if f.endswith('.css'):
                t = open(os.path.join(d, f), encoding='utf-8', errors='ignore').read()
                t = re.sub(r'/\*.*?\*/', '', t, flags=re.S)
                # selectors only: drop declaration values (colors like #fff, urls with .svg)
                t = re.sub(r'\{[^{}]*\}', '{}', t)
                t = re.sub(r'url\([^)]*\)|"[^"]*"|\'[^\']*\'', '', t)
                ids |= set(re.findall(r'(?<![\w-])[#.][A-Za-z_][\w-]*', t))
    return sorted(i for i in ids if not re.fullmatch(r'#[0-9A-Fa-f]{3,8}', i))


PREP_JS = r"""
return (async () => {
  for (let i = 0; i < 100 && !w.gBrowserInit?.delayedStartupFinished; i++) await sleep(100);
  const {PlacesUtils} = ChromeUtils.importESModule('resource://gre/modules/PlacesUtils.sys.mjs');
  let n = 0;
  for (let i = 0, same = 0, last = -1; i < 60 && same < 6; i++) {
    n = ((await PlacesUtils.promiseBookmarksTree(PlacesUtils.bookmarks.toolbarGuid)).children || []).length;
    same = (n > 0 && n == last) ? same + 1 : 0; last = n; await sleep(500);
  }
  return n;
})();
"""

PROBE_JS = r"""
return (async () => {
  for (let i = 0; i < 100 && !w.gBrowserInit?.delayedStartupFinished; i++) await sleep(100);
  const first = g.selectedTab;
  for (let i = 0; i < 5; i++) g.addTrustedTab('about:blank');
  g.removeTab(first);
  g.selectedTab = g.tabs[1];
  w.document.documentElement.removeAttribute('remotecontrol');
  // the bookmarks of distribution\policies.json arrive a while after startup; the chevron
  // (#PlacesChevron) is collapsed until they overflow the toolbar. Wait until it stops changing.
  // Counting the toolbar's own items stopped too early (6 of 90 once): wait until the bookmark
  // data stops changing, as shoot_case.py does, then until the toolbar shows that many.
  const {PlacesUtils} = ChromeUtils.importESModule('resource://gre/modules/PlacesUtils.sys.mjs');
  let want = 0;
  // waiting until the count stopped changing gave 89 of 90 (2026-12-05): wait for all of them
  for (let i = 0; i < 120 && want < @BOOKMARKS@; i++) {
    want = ((await PlacesUtils.promiseBookmarksTree(PlacesUtils.bookmarks.toolbarGuid)).children || []).length;
    if (want < @BOOKMARKS@) await sleep(500);
  }
  const items = w.document.getElementById('PlacesToolbarItems');
  for (let i = 0; items && i < 80 && items.children.length < want; i++) await sleep(250);
  // the chevron is shown or collapsed by a timer after the toolbar overflows: wait for it too
  const chev = w.document.getElementById('PlacesChevron');
  for (let i = 0, same = 0, last = ''; chev && i < 40 && same < 6; i++) {
    const v = w.getComputedStyle(chev).visibility + chev.getBoundingClientRect().width;
    same = v == last ? same + 1 : 0; last = v; await sleep(500);
  }
  await sleep(1500);
  // the test data must be complete (review, 2026-12-05): all bookmarks of policies.json on the toolbar
  if (want != @BOOKMARKS@ || !items || items.children.length != want)
    return {error: `bookmarks toolbar not ready: ${items ? items.children.length : 'no toolbar'} shown, ${want} loaded, @BOOKMARKS@ expected`};
  const doc = w.document, out = {};
  const props = @PROPS@;
  for (const sel of @SELS@) {
    let els;
    try {
      els = doc.querySelectorAll(sel[0] + CSS.escape(sel.slice(1)));
    } catch (e) { out[sel] = {error: String(e)}; continue; }
    const rec = {count: els.length, els: []};
    for (const el of Array.from(els).slice(0, @PER@)) {
      const cs = w.getComputedStyle(el), r = el.getBoundingClientRect();
      const st = {};
      for (const p of props) st[p] = cs.getPropertyValue(p);
      rec.els.push({tag: el.localName, visible: el.checkVisibility ? el.checkVisibility() : null,
                    style: st, size: [Math.round(r.width), Math.round(r.height)]});
    }
    out[sel] = rec;
  }
  return {version: Services.appinfo.version, ids: out};
})();
"""


def probe(a):
    import vislib as V
    V.assert_outside_repo(a.out)
    if a.case and not a.ccss:
        raise SystemExit('--case needs --ccss')
    # a failed probe must not leave the JSON of an earlier run for compare to read (review,
    # 2026-12-05: a start failure left it, and compare read it and exited 0), nor delete an
    # earlier result by mistake: an existing --out is refused unless --replace is given, and
    # then removed before Firefox starts
    if os.path.exists(a.out) and not a.replace:
        raise SystemExit(f'{a.out} exists: use a new --out for each run, or --replace')
    for f in (a.out, a.out + '.tmp'):
        if os.path.exists(f):
            os.remove(f)
    prof = os.path.join(V.WORK, 'profiles', f'probe-fx{a.fx}')
    V.stop_fx()
    if os.path.exists(prof):
        shutil.rmtree(prof)
    os.makedirs(prof)
    shutil.copy(os.path.join(V.HERE, 'user.js'), os.path.join(prof, 'user.js'))
    d = {}
    if a.case:
        import cases
        d = cases.get(a.case)
        if d.get('theme'):
            with open(os.path.join(prof, 'user.js'), 'a', encoding='utf-8') as f:
                f.write(f'\nuser_pref("extensions.activeThemeID", "{d["theme"]}");\n')
    if a.pref:
        with open(os.path.join(prof, 'user.js'), 'a', encoding='utf-8') as f:
            f.write('\n' + ''.join(V.pref_line(kv) for kv in a.pref))
    V.install_ccss(a.rev, prof, enable=d.get('enable', []), disable=d.get('disable', []),
                   disable_all=d.get('disable_all', False))
    chrome = os.path.join(prof, 'chrome')
    sels = identifiers(chrome)
    if not a.ccss:
        shutil.rmtree(chrome)
    # 1st start only imports the bookmarks of policies.json and quits: the last one arrives
    # at the next start (89 of 90 in one start, 2026-12-05; shoot_case.py starts twice too)
    V.start_fx(a.fx, prof)
    try:
        mn = V.Marionette()
        mn.timeout(120)
        mn.js(PREP_JS)
        try:
            mn.js('w.setTimeout(() => Services.startup.quit(Ci.nsIAppStartup.eAttemptQuit), 200); return 1')
        except Exception:
            pass
        for _ in range(100):
            if not V.fx_running():
                break
            time.sleep(0.2)
    finally:
        V.stop_fx()
    V.start_fx(a.fx, prof)
    try:
        mn = V.Marionette()
        mn.timeout(300)
        r = mn.js(PROBE_JS.replace('@PROPS@', json.dumps(LAYOUT_PROPS))
                  .replace('@SELS@', json.dumps(sels)).replace('@PER@', str(PER_SEL))
                  .replace('@BOOKMARKS@', str(V.BOOKMARKS)))
    finally:
        V.stop_fx()
    if 'error' in r:
        raise SystemExit(r['error'])
    res = {'fx': a.fx, 'version': r['version'], 'rev': a.rev, 'commit': V.short_rev(a.rev),
           'ccss': a.ccss, 'case': a.case, 'prefs': a.pref, 'props': LAYOUT_PROPS, 'ids': r['ids']}
    tmp = a.out + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    os.replace(tmp, a.out)
    found = sum(1 for v in r['ids'].values() if v.get('count'))
    print(f'{len(sels)} identifiers, {found} present in the browser window -> {a.out}')


def compare(a):
    with open(a.old, encoding='utf-8') as old_file:
        old = json.load(old_file)
    with open(a.new, encoding='utf-8') as new_file:
        new = json.load(new_file)
    if (old['ccss'], old.get('case')) != (new['ccss'], new.get('case')):
        print('warning: the two probes differ in CustomCSSforFx installation or case')
    for name, record in (('A', old), ('B', new)):
        options = record.get('case') or 'default'
        installed = f'installed, case {options}' if record['ccss'] else 'not installed'
        prefs = ', '.join(record.get('prefs') or [])
        print(f"# {name}: Firefox {record['version']} (CustomCSSforFx {record['commit']}: {installed})"
              + (f' with {prefs}' if prefs else ''))

    old_ids, new_ids = old['ids'], new['ids']
    old_keys, new_keys = set(old_ids), set(new_ids)
    sec = {'only_a': sorted(old_keys - new_keys), 'only_b': sorted(new_keys - old_keys),
           'errors': [], 'gone': [], 'new': [], 'counts': [], 'shown': [], 'hidden': [], 'changed': [], 'timing': [], 'unrendered': []}
    compared = 0
    pairs = 0
    for s in sorted(old_keys & new_keys):
        x, y = old_ids[s], new_ids[s]
        errors = [f'{side}: {item["error"]}' for side, item in (('A', x), ('B', y)) if 'error' in item]
        if errors:
            sec['errors'].append(f"{s}  ({', '.join(errors)})")
            continue
        compared += 1
        if x['count'] != y['count']:
            sec['counts'].append(f"{s}  ({x['count']} -> {y['count']})")
        if x['count'] and not y['count']:
            sec['gone'].append(f"{s}  ({x['count']} -> 0)")
            continue
        if y['count'] and not x['count']:
            sec['new'].append(f"{s}  (0 -> {y['count']})")
            continue
        for i, (ex, ey) in enumerate(zip(x['els'], y['els'])):
            pairs += 1
            tag = f'{s}[{i}]' if max(len(x['els']), len(y['els'])) > 1 else s
            if ex['visible'] is False and ey['visible'] is True:
                sec['shown'].append(tag)
            elif ex['visible'] is True and ey['visible'] is False:
                sec['hidden'].append(tag)
            d = [f"{p}: {ex['style'].get(p)} -> {ey['style'].get(p)}" for p in new['props']
                 if ex['style'].get(p) != ey['style'].get(p)]
            if ex['tag'] != ey['tag']:
                d.insert(0, f"tag: {ex['tag']} -> {ey['tag']}")
            if a.sizes and ex['size'] != ey['size']:
                d.append(f"size: {ex['size']} -> {ey['size']}")
            if d and (ex['visible'] or ey['visible']):
                sec['timing' if s in TIMING else 'changed'].append(tag + '\n      ' + '\n      '.join(d))
            elif d and a.hidden:
                sec['unrendered'].append(tag + '\n      ' + '\n      '.join(d))
    print(f"Compared identifiers: {compared} of {len(old_keys | new_keys)} distinct identifiers "
          f"({len(old_keys & new_keys)} recorded on both sides); element pairs: {pairs}")
    titles = {'only_a': 'identifier recorded only in A', 'only_b': 'identifier recorded only in B',
              'errors': 'shared identifiers excluded because of query errors',
              'gone': 'no longer in the browser window', 'new': 'now in the browser window',
              'counts': 'match count changed',
              'shown': 'now rendered', 'hidden': 'no longer rendered',
              'changed': 'computed layout values changed (rendered on at least one side)',
              'timing': 'changed, but these differ from run to run (bookmarks toolbar); probe again to tell',
              'unrendered': 'computed layout values changed, rendered on neither side (closed panels; --hidden)'}
    if not a.hidden:
        del titles['unrendered']
    for k, t in titles.items():
        print(f'## {t}: {len(sec[k])}')
        for line in sec[k]:
            print('   ' + line)
    if not compared:
        print('error: no comparable identifiers', file=sys.stderr)
        return 1
    return 0


ap = argparse.ArgumentParser()
sub = ap.add_subparsers(dest='cmd', required=True)
p = sub.add_parser('probe')
p.add_argument('--fx', required=True)
p.add_argument('--rev', required=True, help='CustomCSSforFx revision whose identifiers are probed')
p.add_argument('--ccss', action='store_true', help='install CustomCSSforFx before probing')
p.add_argument('--case', default='', help='with --ccss: options and theme of this case of cases.py')
p.add_argument('--pref', action='append', default=[], help='name=value pref for the probe profile (repeat the flag)')
p.add_argument('--out', required=True)
p.add_argument('--replace', action='store_true', help='overwrite an existing --out')
c = sub.add_parser('compare')
c.add_argument('old')
c.add_argument('new')
c.add_argument('--sizes', action='store_true')
c.add_argument('--hidden', action='store_true', help='also list changes of elements rendered on neither side')
a = ap.parse_args()
if a.cmd == 'probe':
    probe(a)
else:
    sys.exit(compare(a))
