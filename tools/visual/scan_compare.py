# usage: python3 -I tools/visual/scan_compare.py <a> <b>
#
# Compares two outputs of window_scan.js, state_scan.js or document_scan.js: lines
# "<state> | <element> | <name>=<value> ...". A file can be compressed (.gz).
# Prints each change of a value once, with the number of elements and the first of them; sizes that
# differ by 1px at most and colors that differ by a rounding are left out. At the end, the elements
# that only one side has.
import gzip
import re
import sys

NAME = re.compile(r' (?=[a-z][-a-z]*=)')
COLOR = re.compile(r'rgba?\([^()]*\)|color\(srgb [^()]*\)')


def rgba(m):
    """rgb(), rgba() and color(srgb) written the same way"""
    v = [float(x) for x in re.findall(r'-?[\d.]+(?:e-?\d+)?', m.group(0))]
    if m.group(0).startswith('color'):
        v[:3] = [x * 255 for x in v[:3]]
    v += [1.0] * (4 - len(v))
    return 'rgba({:.0f}, {:.0f}, {:.0f}, {:.2f})'.format(*v) if v[3] else 'transparent'


def load(path):
    d = {}
    for line in (gzip.open if path.endswith('.gz') else open)(path, 'rt', encoding='utf-8'):
        x = line.rstrip('\n').split(' | ')
        if len(x) == 3:
            d[x[0], x[1]] = dict(p.split('=', 1) for p in NAME.split(x[2]))
    return d


def close(a, b, limit):
    """the same value but for numbers that differ by at most limit and colors by a rounding"""
    n = r'-?\d+(?:\.\d+)?'
    c = r'rgba\((\d+), (\d+), (\d+), ([\d.]+)\)'
    for u, v in zip(re.findall(c, a), re.findall(c, b)):
        if any(abs(int(i) - int(j)) > 1 for i, j in zip(u[:3], v[:3])) or abs(float(u[3]) - float(v[3])) > 0.015:
            return False
    a, b = re.sub(c, 'COLOR', a), re.sub(c, 'COLOR', b)
    x, y = re.findall(n, a), re.findall(n, b)
    return re.sub(n, '', a) == re.sub(n, '', b) and len(x) == len(y) and \
        all(abs(float(i) - float(j)) <= limit for i, j in zip(x, y))


def main():
    if len(sys.argv) != 3:
        sys.exit('usage: python3 -I tools/visual/scan_compare.py <a> <b>')
    a, b = load(sys.argv[1]), load(sys.argv[2])
    if not a or not b:
        sys.exit('no scan lines in ' + (sys.argv[1] if not a else sys.argv[2]))
    groups = {}
    for k in a:
        for p, x in a[k].items():
            y = b.get(k, a[k]).get(p, '-')
            x, y = COLOR.sub(rgba, x), COLOR.sub(rgba, y)
            if x != y and not close(x, y, 1 if p == 'size' else 0.05):
                groups.setdefault((k[0], p, x, y), []).append(k[1])
    for (state, p, x, y), els in sorted(groups.items(), key=lambda g: (g[0][0], -len(g[1]))):
        print(f'{len(els)} {state} | {p} {x} -> {y} | {els[0]}')
    for label, keys in (('only in a', a.keys() - b.keys()), ('only in b', b.keys() - a.keys())):
        print(f'{label}: {len(keys)}')
        for state, el in sorted(keys):
            print(f'  {state} | {el}')


if __name__ == '__main__':
    main()
