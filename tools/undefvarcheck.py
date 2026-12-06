#!/usr/bin/env python3
"""List var() references without a fallback whose name nobody defines.

  python3 -I tools/undefvarcheck.py <Firefox tree> <CCSS current/>

A name counts as defined when the Firefox tree declares it (--x: in CSS, or the
name in quotes in JS, where Firefox sets it at run time) or CCSS declares it.
A var() without a fallback to an undefined name makes the declaration invalid at
computed-value time: the property falls back to inherit or initial, which often
looks like a wrong color rather than a missing rule. Prints "undefvar: <count>"
and one line per reference: file  --name.
"""
import os, re, sys


def files(root, exts):
    for d, _, fs in os.walk(root):
        for f in fs:
            if f.endswith(exts):
                yield os.path.join(d, f)


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    tree, cc = sys.argv[1:]
    defined = set()
    for p in files(tree, ('.css', '.mjs', '.js', '.html', '.xhtml', '.inc')):
        t = open(p, encoding='utf-8', errors='ignore').read()
        defined.update(re.findall(r'(--[\w-]+)\s*:', t))
        defined.update(re.findall(r'["\'](--[\w-]+)["\']', t))
    uses = []
    for p in sorted(files(cc, ('.css',))):
        t = re.sub(r'/\*.*?\*/', '', open(p, encoding='utf-8', errors='ignore').read(), flags=re.S)
        defined.update(re.findall(r'(--[\w-]+)\s*:', t))
        for m in re.finditer(r'var\(\s*(--[\w-]+)\s*(,)?', t):
            if not m.group(2):
                uses.append((os.path.relpath(p, cc).replace('\\', '/'), m.group(1)))
    found = sorted({u for u in uses if u[1] not in defined})
    print(f'undefvar: {len(found)}')
    for f, v in found:
        print(f'{f}  {v}')


if __name__ == '__main__':
    main()
