# usage: python3 -I tools/visual/control_compare.py <baseline file> <new file> [--all]
#
# Compares two records of control_scan.js (beaten_scan.py --script control_scan.js). One line for
# each property and pair of values, with the number of elements, the states and up to three of them.
# States whose difference is the same as in the base state are left out (--all keeps them).
import collections, json, pathlib, re, sys

PROPS = re.findall(r"'([\w-]+)'", re.search(r'const PROPS = \[(.*?)\];', pathlib.Path(__file__).with_name('control_scan.js').read_text(encoding='utf-8'), re.S).group(1))


def load(p):
    d, page = {}, None
    for x in open(p, encoding='utf-8'):
        if x.startswith('## '):
            page = x[3:].rsplit(': ', 1)[0].strip()
            if 'FAILED' in x:
                print('not compared:', x.strip())
        elif x.startswith('['):
            k, r = json.loads(x)
            d[(page, k)] = r
    return d


a, b = load(sys.argv[1]), load(sys.argv[2])
out = collections.defaultdict(list)
for k in a.keys() & b.keys():
    base = {i for i, (x, y) in enumerate(zip(a[k]['base'], b[k]['base'])) if x != y}
    for s in a[k]:
        if s not in b[k]:
            continue
        if not a[k][s] or not b[k][s]:  # a ::before or ::after that only one version has
            if a[k][s] or b[k][s]:
                out[(s, 'none' if not a[k][s] else 'shown', 'none' if not b[k][s] else 'shown')].append((s, k[1], k[0]))
            continue
        for i, (x, y) in enumerate(zip(a[k][s], b[k][s])):
            if PROPS[i] == 'content' and x.startswith(('-moz-label-content', '-moz-alt-content')):  # the text itself
                continue
            if x != y and (s == 'base' or i not in base or '--all' in sys.argv):
                out[(PROPS[i], x, y)].append((s, k[1], k[0]))
for (p, x, y), v in sorted(out.items(), key=lambda t: -len(t[1])):
    names = sorted({(c, g) for _, c, g in v}, key=lambda t: (t[1] != 'window', t))
    print(f'{p} | {x} -> {y} | {len(v)} | {" ".join(sorted({s for s, _, _ in v}))} | ' + ' ;; '.join(f'{g}: {c}' for c, g in names[:3]))
print(f'{len(a.keys() & b.keys())} elements in both, {len(a.keys() - b.keys())} only in the first, {len(b.keys() - a.keys())} only in the second, {len(out)} lines')
