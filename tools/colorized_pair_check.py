"""Ids that get an icon in an icon module but no colour in its _colorized module.

usage: python3 -I tools/colorized_pair_check.py [current dir]

For each <name>.css next to a <name>_colorized.css (appbutton_popup_icons, and the other icon
modules that have a colorized companion), lists the ids whose rules set list-style-image,
background-image or content: url() in <name>.css and that <name>_colorized.css (or a file it imports, other than <name>.css) never names.
Panel views and other containers show up too; check each id. Exit code 1 when an id is listed."""
import os
import re
import sys

cur = sys.argv[1] if len(sys.argv) > 1 else 'current'
bad = 0
for root, _, files in os.walk(cur):
    for f in sorted(files):
        if not f.endswith('_colorized.css'):
            continue
        base = os.path.join(root, f.replace('_colorized.css', '.css'))
        if not os.path.exists(base):
            continue
        strip = lambda p: re.sub(r'/\*.*?\*/', '', open(p, encoding='utf-8').read(), flags=re.S)
        a, c = strip(base), strip(os.path.join(root, f))
        # a colorized module may take its colours from another module it imports
        for imp in re.findall(r'''@import\s+(?:url\()?["']([^"']+)''', c):
            q = os.path.normpath(os.path.join(root, imp))
            if q != os.path.normpath(base) and os.path.exists(q):
                c += strip(q)
        ids = set()
        for m in re.finditer(r'([^{}]*)\{([^{}]*)\}', a):
            if re.search(r'list-style-image|background-image|content:\s*url', m.group(2)):
                ids |= set(re.findall(r'#([\w-]+)', m.group(1)))
        miss = sorted(ids - set(re.findall(r'#([\w-]+)', c)))
        for i in miss:
            print(f'{os.path.relpath(base, cur)}: #{i}')
        bad += len(miss)
print(f'without colour: {bad}')
sys.exit(1 if bad else 0)
