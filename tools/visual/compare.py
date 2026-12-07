# Compares two capture sets from shoot.py scene by scene and writes a self-contained HTML report.
#   python3 -I tools/visual/compare.py --a <work>\visual\fx142-upstream --b <work>\visual\fx142-master
#       --out <work>\report\visual-fx142-upstream-vs-master
# A pixel counts as changed when |dR|+|dG|+|dB| >= --tolerance (default 24).
# Only the images a case's case.json lists as written by that run are compared. A case with
# no case.json, or with failed scenes, is marked as failed ("撮影失敗") instead of compared
# against whatever PNG is in the folder; the run then ends with exit code 1. Older capture
# sets whose case.json has no file list are trusted only when no scene failed.
# A scene that only one side captured also ends the run with exit code 1 (since 2026-12-05).
import argparse
import hashlib
import html
import json
import os
import shutil
import sys

from PIL import Image, ImageChops, ImageMath

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python -I leaves the script folder off sys.path
import cases  # noqa: E402
import vislib as V  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('--a', required=True, help='capture folder, the "before" side')
ap.add_argument('--b', required=True, help='capture folder, the "after" side')
ap.add_argument('--out', required=True, help='report folder (index.html + img/)')
ap.add_argument('--label-a', default='')
ap.add_argument('--label-b', default='')
ap.add_argument('--tolerance', type=int, default=24)
ap.add_argument('--cases', default='', help='comma-separated: compare only these cases; each must be captured on both '
                'sides (for a C shot again for some cases against a full B). The final check compares every case.')
a = ap.parse_args()
V.assert_outside_repo(a.out)
only = [c for c in a.cases.split(',') if c]
for c in only:  # before any folder is made: an unknown name stops here
    cases.get(c)
for side in (a.a, a.b):
    if not os.path.isdir(side):
        raise SystemExit(f'no capture folder: {side}')


def canvas(im, w, h):
    """RGB on a black w x h canvas, and a mask of where the image is."""
    c = Image.new('RGB', (w, h))
    c.paste(im.convert('RGB'), (0, 0))
    m = Image.new('L', (w, h))
    m.paste(255, (0, 0, im.width, im.height))
    return c, m


CELL = 16  # regions: changed pixels grouped on a CELL-px grid, touching cells joined


def regions(mask):
    """[(x0, y0, x1, y1, changed pixels)] of the separate changed areas, largest first."""
    w, h = mask.size
    if not mask.getbbox():
        return []
    small = mask.reduce(CELL)  # a cell is non-zero when any of its pixels changed
    sw, sh = small.size
    sp = small.load()
    on = {(x, y) for y in range(sh) for x in range(sw) if sp[x, y]}
    out, seen = [], set()
    for k in sorted(on):
        if k in seen:
            continue
        stack, cells = [k], []
        seen.add(k)
        while stack:
            cx, cy = stack.pop()
            cells.append((cx, cy))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    n = (cx + dx, cy + dy)
                    if n in on and n not in seen:
                        seen.add(n)
                        stack.append(n)
        xs, ys = [c[0] for c in cells], [c[1] for c in cells]
        x0, y0, x1, y1 = min(xs) * CELL, min(ys) * CELL, min(w, (max(xs) + 1) * CELL), min(h, (max(ys) + 1) * CELL)
        part = mask.crop((x0, y0, x1, y1))
        pb = part.getbbox()  # tight box of the changed pixels in the area
        out.append((x0 + pb[0], y0 + pb[1], x0 + pb[2] - 1, y0 + pb[3] - 1, part.histogram()[255]))
    return sorted(out, key=lambda r: -r[4])


def region_sig(pa, pb, regs):
    """The areas and what A and B show in each: scenes group only when both are the same."""
    out = []
    with Image.open(pa) as ia, Image.open(pb) as ib:
        ia, ib = ia.convert('RGB'), ib.convert('RGB')
        for x0, y0, x1, y1, _ in regs:
            box = (x0, y0, x1 + 1, y1 + 1)
            out.append((x0, y0, x1, y1, hashlib.sha1(ia.crop(box).tobytes()).hexdigest()[:12],
                        hashlib.sha1(ib.crop(box).tobytes()).hexdigest()[:12]))
    return tuple(out)


def diff(pa, pb, pout, tol):
    """Returns (changed, x0, y0, x1, y1, total, regions); writes a diff image: B faded, changed pixels red."""
    with Image.open(pa) as ia, Image.open(pb) as ib:
        w, h = max(ia.width, ib.width), max(ia.height, ib.height)
        ca, ma = canvas(ia, w, h)
        cb, mb = canvas(ib, w, h)
    r, g, b = ImageChops.difference(ca, cb).split()
    over = ImageMath.lambda_eval(lambda e: ((e['r'] + e['g'] + e['b']) >= tol) * 255, r=r, g=g, b=b).convert('L')
    mask = ImageChops.lighter(over, ImageChops.difference(ma, mb))  # also where only one image has pixels
    n = mask.histogram()[255]
    bbox = mask.getbbox()
    base = ca.copy()
    base.paste(cb, (0, 0), mb)
    out = base.point(lambda v: 255 - (255 - v) // 4)
    out.paste((255, 0, 0), (0, 0, w, h), mask)
    out.save(pout)
    x0, y0, x1, y1 = (bbox[0], bbox[1], bbox[2] - 1, bbox[3] - 1) if bbox else (w, h, -1, -1)
    return n, x0, y0, x1, y1, w * h, regions(mask)


def crop(pa, pb, pout, x0, y0, x1, y1):
    """Side-by-side zoomed crop of the changed area: A on the left, B on the right."""
    with Image.open(pa) as ia, Image.open(pb) as ib:
        pad = 24
        W, H = max(ia.width, ib.width), max(ia.height, ib.height)
        cx, cy = max(0, x0 - pad), max(0, y0 - pad)
        cw, ch = min(W, x1 + pad) - cx, min(H, y1 + pad) - cy
        s = max(1, min(3, 640 // max(cw, 1)))
        if cw * s > 900:
            s = 1
        o = Image.new('RGB', (cw * s * 2 + 12, ch * s), (80, 80, 80))
        for im, x in ((ia, 0), (ib, cw * s + 12)):
            part = im.convert('RGBA').crop((cx, cy, cx + cw, cy + ch)).resize((cw * s, ch * s), Image.NEAREST)
            o.paste(part, (x, 0), part)
        o.save(pout)


def meta(d, c):
    p = os.path.join(d, c, 'case.json')
    if os.path.exists(p):
        # an unreadable case.json, or one with a field of the wrong type, is that case's
        # capture failure (vislib.read_case; captured() says why)
        return V.read_case(p)[0]
    return None


def captured(d, c):
    """(set of image names this run wrote, problem or None); (None, None) when the case is not in d."""
    cd = os.path.join(d, c)
    if not os.path.isdir(cd):
        return None, None
    m = meta(d, c)
    if m is None and os.path.exists(os.path.join(cd, 'case.json')):
        return set(), 'case.json が読めない・形が違う(' + V.read_case(os.path.join(cd, 'case.json'))[1] + ')'
    if m is None:
        return set(), 'case.json なし(撮影が途中で止まった)'
    if 'files' in m:
        names = {f[:-4] for f in m['files'] if os.path.exists(os.path.join(cd, f))}
        lost = [f for f in m['files'] if not os.path.exists(os.path.join(cd, f))]
        prob = []
        if m.get('failed'):
            prob.append('失敗したシーン: ' + ', '.join(m['failed']))
        if lost:
            prob.append('case.json にある画像がない: ' + ', '.join(lost))
        return names, '; '.join(prob) or None
    if m.get('failed'):  # older format: which PNG is from this run is unknown
        return set(), '失敗したシーン: ' + ', '.join(m['failed']) + '(古い形式のため、このケースの画像は比べない)'
    return {f[:-4] for f in os.listdir(cd) if f.lower().endswith('.png')}, None


def e(s):
    return html.escape(str(s)).replace("&#x27;", "&#39;")


def pct(n, total):
    v = round(100.0 * n / total, 3)
    return str(int(v)) if v == int(v) else str(v)


la = a.label_a or os.path.basename(os.path.normpath(a.a))
lb = a.label_b or os.path.basename(os.path.normpath(a.b))
img = os.path.join(a.out, 'img')
os.makedirs(img, exist_ok=True)
rows = []
problems = {}  # (case, 'A' or 'B') -> text
# a case shoot.py planned (planned.json) but left no folder for, because it stopped before
# it, is a capture failure, not "one side only" (review, 2026-12-05). Cases left out with
# --cases are not planned.
planned = set()
for side, d in (('A', a.a), ('B', a.b)):
    pl, bad = V.read_planned(d)
    if only:
        pl = [c for c in pl or [] if c in only]
    if bad:
        problems[('(set)', side)] = bad
    for c in pl or []:
        planned.add(c)
        if not os.path.isdir(os.path.join(d, c)):
            problems[(c, side)] = '予定していたケースが撮れていない(撮影が途中で止まった)'
case_list = [c for c in cases.NAMES if os.path.isdir(os.path.join(a.a, c)) or os.path.isdir(os.path.join(a.b, c)) or c in planned]
if only:
    # every case asked for must be on both sides; a case missing on one side is a failure here
    for c in only:
        for side, d in (('A', a.a), ('B', a.b)):
            if not os.path.isdir(os.path.join(d, c)):
                problems[(c, side)] = '--cases で指定したケースがない'
    case_list = [c for c in cases.NAMES if c in only]
for c in case_list:
    fa, pra = captured(a.a, c)
    fb, prb = captured(a.b, c)
    for side, pr in (('A', pra), ('B', prb)):
        if pr:
            problems[(c, side)] = pr
    names = (fa or set()) | (fb or set())
    # a scene neither side has, because a side failed, still gets a row
    for d, f in ((a.a, fa), (a.b, fb)):
        if f is not None and f == set() and os.path.isdir(os.path.join(d, c)):
            names |= {x[:-4] for x in os.listdir(os.path.join(d, c)) if x.lower().endswith('.png')}
    for s in sorted(names, key=str.lower):
        pa, pb = os.path.join(a.a, c, f'{s}.png'), os.path.join(a.b, c, f'{s}.png')
        rid = f'{c}--{s}'
        r = dict(case=c, scene=s, id=rid, changed=-1, pct='0')
        ok_a, ok_b = fa is not None and s in fa, fb is not None and s in fb
        if not (ok_a and ok_b):
            miss = [x for x, ok, f, pr in (('A', ok_a, fa, pra), ('B', ok_b, fb, prb)) if not ok and pr]
            r['failed'] = miss
        if ok_a and ok_b:
            shutil.copy(pa, os.path.join(img, f'{rid}-a.png'))
            shutil.copy(pb, os.path.join(img, f'{rid}-b.png'))
            dd = diff(pa, pb, os.path.join(img, f'{rid}-d.png'), a.tolerance)
            r['changed'], r['pct'] = dd[0], pct(dd[0], dd[5])
            r['regions'] = dd[6]
            r['sig'] = region_sig(pa, pb, dd[6])
            if dd[0] > 0:
                crop(pa, pb, os.path.join(img, f'{rid}-z.png'), *dd[1:5])
                # one crop per separate area too, so each can be looked at alone (regions.txt)
                if len(dd[6]) > 1:
                    for i, g in enumerate(dd[6][:8], 1):
                        crop(pa, pb, os.path.join(img, f'{rid}-z{i}.png'), *g[:4])
            else:  # the page shows only A for an unchanged scene
                os.remove(os.path.join(img, f'{rid}-d.png'))
                os.remove(os.path.join(img, f'{rid}-b.png'))
        rows.append(r)

found = sorted({r['scene'] for r in rows}, key=str.lower)
scene_order = ['toolbox', 'window', 'appmenu', 'urlbar', 'pagecontext', 'tabcontext', 'menubar', 'bmmenu', 'sidebar',
               'about-preferences', 'about-addons']
scenes = [s for s in scene_order if s in found] + [s for s in found if s not in scene_order]
tol = a.tolerance
h = [f"""<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><title>CCSS visual check: {e(la)} vs {e(lb)}</title>
<style>
body{{font:14px/1.5 system-ui,'Yu Gothic UI',sans-serif;margin:24px;color:#222;background:#fafafa}}
h1{{font-size:20px}} h2{{font-size:16px;margin-top:32px;border-top:1px solid #ccc;padding-top:12px}}
table{{border-collapse:collapse;background:#fff}} td,th{{border:1px solid #ccc;padding:4px 8px;text-align:center}}
td.same{{color:#999}} td.diff{{background:#ffe1e1;font-weight:600}} td.miss{{background:#eee;color:#999}} td.fail{{background:#fff3c4;color:#7a5a00;font-weight:600}} .prob{{color:#7a5a00}}
td a{{color:inherit}} .why{{color:#555;font-size:13px;text-align:left;max-width:420px}}
.pair{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px}} .pair figure{{margin:0}} .pair img,.zoom img{{width:100%;border:1px solid #bbb;background:#fff}}
figcaption{{font-size:12px;color:#555}} .zoom img{{width:auto;max-width:100%}} .meta{{font-size:12px;color:#555}}
.flip{{position:relative;display:inline-block;max-width:100%}} .flip img{{max-width:100%;border:1px solid #bbb}} .flip img.b{{position:absolute;left:0;top:0;opacity:0}} .flip:hover img.b{{opacity:1}}
</style></head><body>
<h1>CCSS 画面比較:A = {e(la)} / B = {e(lb)}</h1>
<p class="meta">差分は 1 画素ごとに RGB の差の合計が {tol} 以上のものを数えています。赤い所が違う画素です。比較画像の上にマウスを置くと A → B に切り替わります。</p>
<table><tr><th>ケース</th>
"""]
h += [f'<th>{e(s)}</th>' for s in scenes]
h.append('<th>理由・設定</th></tr>')
for c in case_list:
    ma, mb = meta(a.a, c), meta(a.b, c)
    h.append(f'<tr><th>{e(c)}</th>')
    for s in scenes:
        r = next((r for r in rows if r['case'] == c and r['scene'] == s), None)
        if not r:
            h.append('<td class="miss"></td>')
        elif r.get('failed'):
            h.append(f'<td class="fail">撮影失敗({e("・".join(r["failed"]))})</td>')
        elif r['changed'] < 0:
            h.append('<td class="miss">片方のみ</td>')
        elif r['changed'] == 0:
            h.append(f'<td class="same"><a href="#{r["id"]}">同じ</a></td>')
        else:
            h.append(f'<td class="diff"><a href="#{r["id"]}">{r["pct"]}%</a></td>')
    why = (ma or mb or {}).get('why', '')
    opts = ', '.join((ma or {}).get('options', []))
    probs = ''.join(f'<br><span class="prob">撮影失敗 {s}: {e(problems[(c, s)])}</span>' for s in 'AB' if (c, s) in problems)
    h.append(f'<td class="why">{e(why)}<br><small>{e(opts)}</small>{probs}</td></tr>')
h.append('</table>')
m1 = next((m for m in (meta(a.a, c) for c in case_list) if m), None)
m2 = next((m for m in (meta(a.b, c) for c in case_list) if m), None)
if m1 and m2:
    h.append(f'<p class="meta">A: Firefox {e(m1["firefox"])}, CCSS {e(m1["rev"])} ({e(m1["commit"])}), {e(m1["time"])}'
             f'<br>B: Firefox {e(m2["firefox"])}, CCSS {e(m2["rev"])} ({e(m2["commit"])}), {e(m2["time"])}</p>')
for c in case_list:
    h.append(f'<h2>{e(c)}</h2>')
    for r in (r for r in rows if r['case'] == c):
        if r['changed'] < 0:
            continue
        i = r['id']
        if r['changed'] == 0:
            h.append(f'<details id="{i}"><summary>{e(r["scene"])}:同じ</summary><img src="img/{i}-a.png" style="max-width:100%"></details>')
            continue
        h.append(f"""
<h3 id="{i}">{e(r['scene'])}:{r['changed']} 画素 ({r['pct']}%)</h3>
<div class="zoom"><figure><img src="img/{i}-z.png"><figcaption>違う範囲の拡大(左 A、右 B)</figcaption></figure></div>
<div class="pair">
<figure><a href="img/{i}-a.png"><img src="img/{i}-a.png"></a><figcaption>A: {e(la)}</figcaption></figure>
<figure><a href="img/{i}-b.png"><img src="img/{i}-b.png"></a><figcaption>B: {e(lb)}</figcaption></figure>
<figure><a href="img/{i}-d.png"><img src="img/{i}-d.png"></a><figcaption>違う画素(赤)</figcaption></figure>
</div>
<p><span class="flip"><img src="img/{i}-a.png"><img class="b" src="img/{i}-b.png"></span></p>
""")
h.append('</body></html>')
with open(os.path.join(a.out, 'index.html'), 'w', encoding='utf-8', newline='\n') as f:
    f.write(''.join(h))
changed = [r for r in rows if r['changed'] != 0 and not r.get('failed')]
# regions.txt: the changed areas as text, and the scenes whose areas are the same, so that a
# change seen in every case (the tab strip, say) is looked at once, through one crop
groups = {}
for r in changed:
    if r['changed'] > 0:
        sig = r['sig']
        groups.setdefault((r['scene'], sig), []).append(r)
with open(os.path.join(a.out, 'regions.txt'), 'w', encoding='utf-8', newline='\n') as f:
    f.write(f'# changed areas (x0,y0-x1,y1 px, changed px) per scene; crops in img/<case>--<scene>-z<N>.png '
            f'(-z.png when one area). Scenes are one group only when the areas and what A and B show there are '
            f'the same; each case\'s own crops are listed.\n')
    for (scene, sig), rs in sorted(groups.items(), key=lambda kv: (kv[0][0], -len(kv[1]))):
        f.write(f'\n{scene}: {len(rs)} case(s): {", ".join(x["case"] for x in rs)}\n')
        one = len(rs[0]['regions']) == 1
        for i, g in enumerate(rs[0]['regions'][:8], 1):
            z = f'{rs[0]["id"]}-z.png' if one else f'{rs[0]["id"]}-z{i}.png'
            f.write(f'  {g[0]},{g[1]}-{g[2]},{g[3]}  {g[4]} px  {z}\n')
        if len(rs[0]['regions']) > 8:
            f.write(f'  ... {len(rs[0]["regions"]) - 8} more areas (see the -z.png of the whole)\n')
        if len(rs) > 1:
            f.write('  same in: ' + ', '.join(f'{x["id"]}-z.png' for x in rs[1:]) + '\n')
if changed:
    print(f'{"case":<16} {"scene":<20} {"changed":>9} {"pct":>8}')
    for r in changed:
        print(f'{r["case"]:<16} {r["scene"]:<20} {r["changed"]:>9} {r["pct"]:>8}')
print('report:', os.path.join(a.out, 'index.html'))
print('areas:', os.path.join(a.out, 'regions.txt'))
if problems:
    print('capture failures (not compared; shown as 撮影失敗 in the report):')
    for (c, s), pr in problems.items():
        print(f'  {c} {s}: {pr}')
    sys.exit(1)
# a scene that only one side captured, though neither side reports a failure, is not
# compared either: the check is incomplete (review, 2026-12-05: it ended with 0 when another
# scene could be compared)
one_side = [r for r in rows if r['changed'] < 0 and not r.get('failed')]
if one_side:
    print('scenes captured on one side only (not compared):')
    for r in one_side:
        print(f'  {r["case"]} {r["scene"]}')
    sys.exit(1)
pairs = sum(1 for r in rows if r['changed'] >= 0)
if not pairs:  # no case or no scene that both sides captured (review, 2026-12-04)
    print('nothing compared: the two sets have no case/scene in common')
    sys.exit(1)
