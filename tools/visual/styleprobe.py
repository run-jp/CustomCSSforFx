# Asks a real Firefox what the elements CCSS targets look like, instead of re-deriving it
# from Firefox's CSS (procedure 3.5.3). Windows VM only, like the other visual tools.
#   probe:   python3 -I tools/visual/styleprobe.py probe --fx 150 --rev master [--ccss [--case NAME]] --out <file.json>
#   compare: python3 -I tools/visual/styleprobe.py compare <old.json> <new.json> [--sizes]
# probe starts Firefox --fx with a fresh profile (tools/visual/user.js, Firefox's own defaults
# otherwise), five tabs, and, with --ccss, CCSS at --rev with its default options, or with the
# options and theme of a case of cases.py (--case: the option sets of the screen check). For every
# #id and .class that CCSS at --rev names, it records in the browser window: how many elements
# match, and for the first three: tag, whether it is rendered (checkVisibility), the computed
# values of LAYOUT_PROPS and the rounded size. Firefox resolves the cascade, nesting, @layer,
# -moz-pref() and the platform itself, so nothing here has to be modelled (unlike cssdiff.py,
# propdiff.py, prefdiff_parse.py, which are kept to find candidates; see procedure 1.1).
# compare prints what changed between two probes: identifiers that appeared or disappeared,
# elements that became shown or hidden, tag changes, changed computed values; with --sizes
# also size changes (noisy: titles and window size move them).
# Limits: only the main browser window as it is after startup. Elements of a popup or panel
# that is closed are in the DOM but not rendered (visible false on both sides); elements that
# Firefox creates only when a panel opens, and about: pages, are not probed.
import argparse
import json
import os
import re
import shutil
import sys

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
  const items = w.document.getElementById('PlacesToolbarItems');
  for (let i = 0, same = 0, last = -1; i < 60 && same < 6; i++) {
    const n = items ? items.children.length : 0;
    same = (n > 0 && n == last) ? same + 1 : 0; last = n; await sleep(500);
  }
  // the chevron is shown or collapsed by a timer after the toolbar overflows: wait for it too
  const chev = w.document.getElementById('PlacesChevron');
  for (let i = 0, same = 0, last = ''; chev && i < 40 && same < 6; i++) {
    const v = w.getComputedStyle(chev).visibility + chev.getBoundingClientRect().width;
    same = v == last ? same + 1 : 0; last = v; await sleep(500);
  }
  await sleep(1500);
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
    V.install_ccss(a.rev, prof, enable=d.get('enable', []), disable=d.get('disable', []),
                   disable_all=d.get('disable_all', False))
    chrome = os.path.join(prof, 'chrome')
    sels = identifiers(chrome)
    if a.case and not a.ccss:
        raise SystemExit('--case needs --ccss')
    if not a.ccss:
        shutil.rmtree(chrome)
    V.start_fx(a.fx, prof)
    try:
        mn = V.Marionette()
        mn.timeout(300)
        r = mn.js(PROBE_JS.replace('@PROPS@', json.dumps(LAYOUT_PROPS))
                  .replace('@SELS@', json.dumps(sels)).replace('@PER@', str(PER_SEL)))
    finally:
        V.stop_fx()
    res = {'fx': a.fx, 'version': r['version'], 'rev': a.rev, 'commit': V.short_rev(a.rev),
           'ccss': a.ccss, 'case': a.case, 'props': LAYOUT_PROPS, 'ids': r['ids']}
    tmp = a.out + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    os.replace(tmp, a.out)
    found = sum(1 for v in r['ids'].values() if v.get('count'))
    print(f'{len(sels)} identifiers, {found} present in the browser window -> {a.out}')


def compare(a):
    A = json.load(open(a.old, encoding='utf-8'))
    B = json.load(open(a.new, encoding='utf-8'))
    if (A.get('ccss'), A.get('case')) != (B.get('ccss'), B.get('case')):
        print('warning: the two probes differ in CCSS or case')
    print(f"# {A['version']} ({'CCSS ' + A['commit'] if A['ccss'] else 'no CCSS'})"
          f" -> {B['version']} ({'CCSS ' + B['commit'] if B['ccss'] else 'no CCSS'})")
    sec = {'gone': [], 'new': [], 'shown': [], 'hidden': [], 'changed': [], 'timing': []}
    for s in sorted(set(A['ids']) | set(B['ids'])):
        x, y = A['ids'].get(s), B['ids'].get(s)
        if not x or not y or 'error' in x or 'error' in y:
            continue  # named by CCSS in only one of the two revisions
        if x['count'] and not y['count']:
            sec['gone'].append(f"{s}  ({x['count']} -> 0)")
            continue
        if y['count'] and not x['count']:
            sec['new'].append(f"{s}  (0 -> {y['count']})")
            continue
        for i, (ex, ey) in enumerate(zip(x['els'], y['els'])):
            tag = f'{s}[{i}]' if len(x['els']) > 1 else s
            if ex['visible'] is False and ey['visible'] is True:
                sec['shown'].append(tag)
            elif ex['visible'] is True and ey['visible'] is False:
                sec['hidden'].append(tag)
            d = [f"{p}: {ex['style'].get(p)} -> {ey['style'].get(p)}" for p in B['props']
                 if ex['style'].get(p) != ey['style'].get(p)]
            if ex['tag'] != ey['tag']:
                d.insert(0, f"tag: {ex['tag']} -> {ey['tag']}")
            if a.sizes and ex['size'] != ey['size']:
                d.append(f"size: {ex['size']} -> {ey['size']}")
            if d and (ex['visible'] or ey['visible']):
                sec['timing' if s in TIMING else 'changed'].append(tag + '\n      ' + '\n      '.join(d))
    titles = {'gone': 'no longer in the browser window', 'new': 'now in the browser window',
              'shown': 'now rendered', 'hidden': 'no longer rendered',
              'changed': 'computed layout values changed (rendered on at least one side)',
              'timing': 'changed, but these differ from run to run (bookmarks toolbar); probe again to tell'}
    for k, t in titles.items():
        print(f'## {t}: {len(sec[k])}')
        for line in sec[k]:
            print('   ' + line)


ap = argparse.ArgumentParser()
sub = ap.add_subparsers(dest='cmd', required=True)
p = sub.add_parser('probe')
p.add_argument('--fx', required=True)
p.add_argument('--rev', required=True, help='CCSS revision whose identifiers are probed')
p.add_argument('--ccss', action='store_true', help='install CCSS (default options) before probing')
p.add_argument('--case', default='', help='with --ccss: options and theme of this case of cases.py')
p.add_argument('--out', required=True)
c = sub.add_parser('compare')
c.add_argument('old')
c.add_argument('new')
c.add_argument('--sizes', action='store_true')
a = ap.parse_args()
probe(a) if a.cmd == 'probe' else compare(a)
