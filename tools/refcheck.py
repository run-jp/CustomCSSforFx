# usage: refcheck.py <CCSS current/>
# Lists @import and url() paths in CCSS files that point to a file that does not exist.
# A relative path is resolved against the file that holds it (as Firefox does), and
# commented-out @import lines are checked too: they are the options a user turns on.
# Skipped: chrome:, resource:, data:, moz-extension: and other schemes, and my_user*.css
# (files the user creates). Exit 1 when something is missing.
# Added 2026-12-04 after a review found four broken @import paths inherited from upstream
# (two option lines in userChrome.css, and sidebar_appearance_lwtheme_{bright,dark}.css
# importing ./css/generalui/... from inside css/generalui/).
import os
import re
import sys

IMPORT = re.compile(r'@import\s+(?:url\(\s*)?["\']([^"\']+)["\']')
URL = re.compile(r'url\(\s*["\']?([^"\')]+?)["\']?\s*\)')
SCHEME = re.compile(r'^[a-zA-Z][a-zA-Z0-9+.-]*:')


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__ if __doc__ else 'usage: refcheck.py <CCSS current/>')
    root = os.path.abspath(sys.argv[1])
    bad = 0
    for d, dirs, names in os.walk(root):
        dirs.sort()
        for n in sorted(names):
            if not n.endswith('.css'):
                continue
            f = os.path.join(d, n)
            rel = os.path.relpath(f, root).replace(os.sep, '/')
            with open(f, encoding='utf-8-sig', errors='replace') as fh:
                lines = fh.read().splitlines()
            for i, line in enumerate(lines, 1):
                seen = set()
                for kind, rx in (('import', IMPORT), ('url', URL)):
                    for m in rx.finditer(line):
                        p = m.group(1).strip()
                        if p in seen or SCHEME.match(p) or p.startswith('#') or 'my_user' in p:
                            continue
                        seen.add(p)
                        target = os.path.normpath(os.path.join(d, p.split('?')[0].split('#')[0]))
                        if not os.path.exists(target):
                            print(f'{rel}:{i} {kind} {p}')
                            bad += 1
    if bad:
        print(f'({bad} missing)')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
