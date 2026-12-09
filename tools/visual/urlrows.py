# Address bar result rows: runs a few queries in a new profile and records, for every row, the box
# and some computed styles of its parts (favicon, type icon (badge), title, url, action and others),
# plus a capture of the open result list per query.
# Compare two records with --diff A.json B.json: every part whose box or style differs is listed
# (parts that exist only with Nova and show nothing: no width, hidden, collapsed, are left out); exit code 1 when any differs.
#   python3 -I tools/visual/urlrows.py --fx 158-en --rev <rev> --nova true --name on --out <dir> [--enable X] [--disable Y]
#   python3 -I tools/visual/urlrows.py --diff <dir>/off.json <dir>/on.json
import argparse, json, os, shutil, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python -I leaves the script folder off sys.path
import vislib as V

ap = argparse.ArgumentParser()
ap.add_argument('--fx'); ap.add_argument('--rev'); ap.add_argument('--nova', choices=['true', 'false'])
ap.add_argument('--name'); ap.add_argument('--out')
ap.add_argument('--enable', action='append', default=[], help='option to turn on (file name without .css; repeat)')
ap.add_argument('--disable', action='append', default=[], help='option to turn off (repeat)')
ap.add_argument('--diff', nargs=2, metavar=('A', 'B'))
a = ap.parse_args()

# parts that only Nova has; empty (zero size) they show nothing
NOVA_ONLY = ('row-body-description', 'row-body-bottom', 'user-context', 'switchToTab-accessory')


def diff(pa, pb):
    A, B = [json.load(open(p, encoding='utf-8')) for p in (pa, pb)]
    n = 0
    for q in A:
        ra, rb = A[q]['rows'], B.get(q, {}).get('rows', [])
        if len(ra) != len(rb):
            print(f'{q!r}: {len(ra)} rows | {len(rb)} rows'); n += 1
        for i, (x, y) in enumerate(zip(ra, rb)):
            for k in sorted(set(x) | set(y)):
                if k == 'type':
                    continue
                u, v = x.get(k), y.get(k)
                if u is None or v is None:
                    w = u or v
                    if k in NOVA_ONLY and (w.get('r') == 'zero' or w['r'][2] == 0 or w.get('display') == 'none'
                                           or w.get('visibility') in ('hidden', 'collapse')):
                        continue
                    print(f'{q!r} row {i} ({x["type"]}) {k}: only in {"A" if v is None else "B"}'); n += 1
                    continue
                for p in sorted(set(u) | set(v)):
                    if u.get(p) != v.get(p):
                        print(f'{q!r} row {i} ({x["type"]}) {k}.{p}: {u.get(p)} | {v.get(p)}'); n += 1
    print(f'{n} difference(s)')
    sys.exit(1 if n else 0)


if a.diff:
    diff(*a.diff)
for x in ('fx', 'rev', 'nova', 'name', 'out'):
    if not getattr(a, x):
        sys.exit(f'--{x} is needed')
V.assert_outside_repo(a.out)
os.makedirs(a.out, exist_ok=True)
prof = os.path.join(V.WORK, 'profiles', f'urlrows-fx{a.fx}')
V.stop_fx()
shutil.rmtree(prof, ignore_errors=True)
V.install_ccss(a.rev, prof, enable=a.enable, disable=a.disable)
with open(os.path.join(prof, 'user.js'), 'w', encoding='utf-8', newline='\n') as f:
    f.write(open(os.path.join(V.HERE, 'user.js'), encoding='utf-8').read()
            + f'\nuser_pref("browser.nova.enabled", {a.nova});\n')
V.start_fx(a.fx, prof)
m = V.Marionette()
time.sleep(4)
# two open tabs (switch-to-tab rows) and two history entries (history rows); the bookmarks come from user.js
m.js("""return (async()=>{ const g=w.gBrowser; for (const u of ['https://example.com/3','https://example.com/5'])
  g.addTab(u,{triggeringPrincipal:Services.scriptSecurityManager.getSystemPrincipal()});
await w.PlacesUtils.history.insertMany([1,2].map(i=>({url:'https://example.org/visual-check/page-'+i,
  title:'Visual check page '+i, visits:[{date:new Date()}]})));
return 1; })();""")
time.sleep(3)
PROBE = r"""return (async()=>{
const d=w.document; const q=@Q@;
w.gURLBar.focus(); w.gURLBar.search(q); try { await w.gURLBar.lastQueryContextPromise; } catch (e) {}
await new Promise(r => w.setTimeout(r, 2500));
const R=e=>{const b=e.getBoundingClientRect(); return b.width||b.height ? [b.x,b.y,b.width,b.height].map(v=>Math.round(v*2)/2) : 'zero'};
const P=['display','visibility','color','fill','background-image','background-color','mask-image','font-size','font-weight','opacity','margin-inline-start','padding-inline'];
const S=e=>{const cs=w.getComputedStyle(e); const o={r:R(e)}; for (const p of P) o[p]=cs.getPropertyValue(p).slice(0,90); return o};
const rows=[...d.querySelectorAll('#urlbar .urlbarView-row')].filter(r=>r.getBoundingClientRect().height);
const out=rows.map(r=>{ const o={type: r.getAttribute('type'), row:{r:R(r), 'background-color': w.getComputedStyle(r).backgroundColor}};
  for (const k of ['favicon','type-icon','title','url','action','title-separator','tail-prefix','tags','row-body-description','row-body-bottom','user-context','switchToTab-accessory']) {
    const e=r.querySelector('.urlbarView-'+k); if (e) o[k]=S(e); }
  return o; });
return {rows: out, sx: w.mozInnerScreenX, sy: w.mozInnerScreenY}; })();
"""
res = {}
# bookmarks, autofill and history, and the bookmark, tab and history search modes
for i, q in enumerate(['Bookmark', 'example.com/', '* Bookmark', '% example', '^ Visual']):
    r = m.js(PROBE.replace('@Q@', json.dumps(q)))
    res[q] = {'rows': r['rows']}
    V.save_rect(os.path.join(a.out, f'{a.name}-q{i}.png'), r['sx'], r['sy'], 1300, 520)
    m.js("w.gURLBar.view.close(); w.gURLBar.searchMode=null; w.gURLBar.handleRevert(); w.gURLBar.blur(); return 1")
    time.sleep(0.8)
with open(os.path.join(a.out, f'{a.name}.json'), 'w', encoding='utf-8') as f:
    json.dump(res, f, indent=1)
V.stop_fx()
shutil.rmtree(prof, ignore_errors=True)
print(a.name, {q: len(v['rows']) for q, v in res.items()})
