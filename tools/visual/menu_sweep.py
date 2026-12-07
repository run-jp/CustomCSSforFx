"""Where the text of every app menu item starts, with the app menu icons of CustomCSSforFx and
without them, to find items that the icons put out of line.

usage: python3 -I tools/visual/menu_sweep.py --fx <version> --profile <name> --rev <commit> --out <dir>

Opens each panelview of the app menu, shows every item in it (also the ones Firefox only shows in
some states: profiles, extensions button removed, tab groups, ...), and records the start of each
item's text. It runs once with the default configuration and once with appbutton_popup_icons and
appbutton_popup_icons_colorized off. An item is reported when, without the icons, its text starts
where most items of its view start, and with the icons it does not. History and bookmark entries
(with their site icons, where Firefox puts the text elsewhere) are left out, and so is every item
inside the list of a Places view, such as the disabled "(Empty)" item of a history list with no entries yet. Exit code 1 when an
item is reported.

<profile> is a folder under <work>\\profiles; register it in profiles.ini (procedure: 撮影用の
プロファイル) so Firefox runs it as a normal start would."""
import argparse
import json
import os
import sys
import time
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python -I leaves the script folder off sys.path
import vislib as V  # noqa: E402

SWEEP = r"""return (async()=>{ const d=w.document; const vid='%s';
  if (!w.PanelUI.panel || w.PanelUI.panel.state!='open') { w.PanelUI.show(); for (let i=0;i<50 && w.PanelUI.panel.state!='open';i++) await sleep(100); await sleep(500); }
  if (vid!='appMenu-mainView') { try { await w.PanelUI.showSubView(vid, w.PanelMultiView.getViewNode(d,'appMenu-more-button2')); } catch(e) { return 'error: '+e; } await sleep(900); }
  const v=w.PanelMultiView.getViewNode(d,vid); if (!v || !v.hasAttribute('visible')) return 'not shown';
  for (const b of v.querySelectorAll('toolbarbutton')) { let e=b; while (e && e!=v) { if (e.hidden) e.hidden=false; e=e.parentNode; } }
  await sleep(600);
  const x0=v.getBoundingClientRect().x; const out=[];
  for (const b of v.querySelectorAll('toolbarbutton')) { const t=b.querySelector(':scope > .toolbarbutton-text'); if (!t) continue;
    const br=b.getBoundingClientRect(); if (br.width<=0 || br.height<=0 || (!t.textContent && !b.getAttribute('label'))) continue;
    if (b.classList.contains('subviewbutton-back') || b.classList.contains('bookmark-item') || b.closest('.toolbaritem-combined-buttons')) continue;
    const pr=v._placesView && v._placesView._rootElt; if (pr && pr.contains(b)) continue;
    out.push([b.id || b.className, Math.round(t.getBoundingClientRect().x + parseFloat(w.getComputedStyle(t).paddingInlineStart) - x0)]); }
  return JSON.stringify(out); })();"""


def run(fx, profile, rev, disable):
    V.install_ccss(rev, profile, disable=disable)
    p = V.start_fx(fx, profile)
    mn = V.Marionette()
    time.sleep(5)
    res = {}
    try:
        mn.js('w.moveTo(0, 0); w.resizeTo(1300, 1000); return 1;')
        time.sleep(1)
        mn.js("return (async()=>{ w.PanelUI.show(); for (let i=0;i<50 && w.PanelUI.panel.state!='open';i++) await sleep(100); await sleep(800); return 1; })();")
        # the views not opened yet are still in the template of appMenu-viewCache
        views = json.loads(mn.js(r"""const d=w.document; const ids=new Set([...d.querySelectorAll('panelview')].map(v => v.id));
          const c=d.getElementById('appMenu-viewCache'); if (c && c.content) for (const v of c.content.querySelectorAll('panelview')) ids.add(v.id);
          return JSON.stringify([...ids].filter(Boolean));"""))
        for vid in views:
            try:
                r = mn.js(SWEEP % vid)
                res[vid] = json.loads(r) if r.startswith('[') else r
            except V.JsError as e:
                res[vid] = 'error: ' + str(e)[:100]
            mn.js('return (async()=>{ w.PanelUI.hide(); await sleep(400); return 1; })();')
    finally:
        try:
            mn.send('Marionette:Quit', {'flags': ['eAttemptQuit']})
        except OSError:
            pass
        for _ in range(60):
            if p.poll() is not None:
                break
            time.sleep(0.5)
        if V.fx_running():
            V.stop_fx()
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--fx', required=True)
    ap.add_argument('--profile', required=True, help='folder name under <work>\\profiles')
    ap.add_argument('--rev', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    V.assert_outside_repo(a.out)
    os.makedirs(a.out, exist_ok=True)
    prof = os.path.join(V.WORK, 'profiles', a.profile)
    on = run(a.fx, prof, a.rev, [])
    off = run(a.fx, prof, a.rev, ['appbutton_popup_icons', 'appbutton_popup_icons_colorized'])
    with open(os.path.join(a.out, 'menu_sweep.json'), 'w', encoding='utf-8') as f:
        json.dump({'on': on, 'off': off}, f, indent=1)
    bad = 0
    for vid, items in on.items():
        if not isinstance(items, list):
            print(f'{vid}: {items}')
            continue
        if not items:
            continue
        mode = Counter(x for _, x in items).most_common(1)[0][0]
        o = dict(off.get(vid)) if isinstance(off.get(vid), list) else {}
        omode = Counter(o.values()).most_common(1)[0][0] if o else None
        out = [(i, x, o.get(i)) for i, x in items if x != mode]
        out = [(i, x, y) for i, x, y in out if y is not None and y == omode]
        print(f'{vid}: {len(items)} items, text at {mode} (without the icons {omode})'
              + ''.join(f'\n  OUT OF LINE {i}: {x} (without the icons {y})' for i, x, y in out))
        bad += len(out)
    print(f'out of line: {bad}')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
