# usage: python3 -I tools/visual/scan_compare.py <a> <b>
#
# Compares two outputs of window_scan.js or state_scan.js: lines "<state> | <element> | <name>=<value> ...".
# Prints each change of a value once, with the number of elements and the first of them; sizes that
# differ by 1px at most are left out. At the end, the elements that only one side has.
import re
import sys

NAME = re.compile(r' (?=(?:border|outline|shadow|color|bg|opacity|padding|margin|radius|font|icon|text|size)=)')


def load(path):
    d = {}
    for line in open(path, encoding='utf-8'):
        x = line.rstrip('\n').split(' | ')
        if len(x) == 3:
            d[x[0], x[1]] = dict(p.split('=', 1) for p in NAME.split(x[2]))
    return d


def close(a, b, limit):
    """the same value but for numbers that differ by at most limit"""
    n = r'-?[\d.]+'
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
