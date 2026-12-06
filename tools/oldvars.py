#!/usr/bin/env python3
"""List custom properties CCSS uses that an older Firefox had and the target Firefox does not.

  python3 -I tools/oldvars.py <target Firefox tree> <older Firefox tree>... [--ccss current]

A renamed Firefox variable often stays in CCSS next to its new name (a declaration of the old
name, or the old name as a var() fallback). CCSS defines and reads it, so undefvarcheck and
deadcheck do not see it. Prints one line per name: the name, the newest older tree that has it,
and the files. Remove them with prune_dead.py --decl.
"""
import os, re, sys


def words(root):
    w = set()
    for d, _, fs in os.walk(root):
        if '.git' in d:
            continue
        for f in fs:
            try:
                w.update(re.findall(r'--[\w-]+', open(os.path.join(d, f), encoding='utf-8', errors='ignore').read()))
            except OSError:
                pass
    return w


def main():
    args = sys.argv[1:]
    ccss = 'current'
    if '--ccss' in args:
        i = args.index('--ccss'); ccss = args[i + 1]; del args[i:i + 2]
    if len(args) < 2:
        sys.exit(__doc__)
    cur = words(args[0])
    old = {}
    for t in args[1:]:
        for n in words(t) - cur:
            old[n] = os.path.basename(os.path.normpath(t))
    hits = {}
    for d, _, fs in os.walk(ccss):
        for f in fs:
            if f.endswith('.css'):
                p = os.path.join(d, f)
                t = re.sub(r'/\*.*?\*/', '', open(p, encoding='utf-8', errors='ignore').read(), flags=re.S)
                for n in set(re.findall(r'--[\w-]+', t)):
                    if n in old:
                        hits.setdefault(n, []).append(os.path.relpath(p, ccss).replace(os.sep, '/'))
    print(f'oldvars: {len(hits)}')
    for n in sorted(hits):
        print(n, old[n], ' '.join(sorted(hits[n])))


if __name__ == '__main__':
    main()
