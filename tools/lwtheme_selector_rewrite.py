#!/usr/bin/env python3
"""Rewrite lightweight-theme selectors that Firefox no longer parses or sets.

  python3 -I tools/lwtheme_selector_rewrite.py [--dry-run] <css dir>

A selector with an unknown pseudo-class makes Firefox drop the whole rule, so these
rules have no effect until rewritten:
  :-moz-lwtheme-brighttext        -> [lwtheme-brighttext]   (root attribute)
  :-moz-lwtheme                   -> [lwtheme]
  [lwt-toolbar-field-brighttext]  -> [lwt-toolbar-field="dark"]
A repeated attribute that the rewrite leaves next to itself ([lwtheme][lwtheme]) is
written once. Files keep their line endings.

The pseudo-classes matched any element, but the attributes are set on the root only.
Every compound selector that carries one of these attributes on another element
(#nav-bar:not([lwtheme])) is listed after the rewrite; move the attribute to
:root by hand (:root:not([lwtheme]) #nav-bar).
"""
import os, re, sys

RULES = [
    (re.compile(r':-moz-lwtheme-brighttext\]'), '[lwtheme-brighttext]'),  # stray ']' after the pseudo-class
    (re.compile(r':-moz-lwtheme-brighttext(?![\w-])'), '[lwtheme-brighttext]'),
    (re.compile(r':-moz-lwtheme(?![\w-])'), '[lwtheme]'),
    (re.compile(r'\[lwt-toolbar-field-brighttext\]'), '[lwt-toolbar-field="dark"]'),
]
DUP = re.compile(r'(\[[\w-]+(?:="[^"]*")?\])\1+')
ROOT_ATTR = re.compile(
    r'(?:^|(?<=[\s,>+~(]))([^\s,>+~(]*?)(?::not\()?\[(?:lwtheme|lwtheme-brighttext|lwt-[\w-]+)(?:=[^\]]*)?\]')
ROOT_HEADS = (':root', 'html', '#main-window', '&')


def rewrite(text):
    n = 0
    for pat, rep in RULES:
        text, k = pat.subn(rep, text)
        n += k
    text, _ = DUP.subn(r'\1', text)
    return text, n


def misplaced(text):
    """Yield (line, compound) for root attributes put on a non-root compound selector."""
    plain = re.sub(r'/\*.*?\*/', lambda m: re.sub(r'[^\n]', ' ', m.group()), text, flags=re.S)
    for m in ROOT_ATTR.finditer(plain):
        head = m.group(1)
        if head and not head.startswith(ROOT_HEADS):
            yield plain.count('\n', 0, m.start()) + 1, m.group().strip()


def main():
    args = sys.argv[1:]
    dry = '--dry-run' in args
    args = [a for a in args if a != '--dry-run']
    if len(args) != 1:
        sys.exit(__doc__)
    total = 0
    for root, _, files in os.walk(args[0]):
        for f in sorted(files):
            if not f.endswith('.css'):
                continue
            p = os.path.join(root, f)
            with open(p, 'rb') as fh:
                text = fh.read().decode('utf-8')
            new, n = rewrite(text)
            for line, sel in misplaced(new):
                print(f'  not on root: {os.path.relpath(p, args[0])}:{line}  {sel}')
            if n:
                total += n
                print(f'{n:3d}  {os.path.relpath(p, args[0])}')
                if not dry:
                    with open(p, 'wb') as fh:
                        fh.write(new.encode('utf-8'))
    print(f'{total} selectors rewritten')


if __name__ == '__main__':
    main()
