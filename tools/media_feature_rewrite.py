#!/usr/bin/env python3
"""Rewrite @media preludes whose features Firefox no longer knows.

  python3 -I tools/media_feature_rewrite.py [--dry-run] <css dir>

RENAME maps a removed feature to the one that now answers the same question: the
feature is replaced in every query, then repeated queries of a list and repeated
terms of an 'and' chain are dropped. DROP lists features that no longer exist and
have no replacement; an @media block that uses one is removed with its rules.
Files keep their line endings.
"""
import os, re, sys

RENAME = {
    '-moz-toolbar-prefers-color-scheme': 'prefers-color-scheme',
}
DROP = ('-moz-windows-classic', '-moz-windows-theme')

MEDIA = re.compile(r'@media\b([^{;]*)\{')


def split_top(s, sep):
    out, depth, cur = [], 0, ''
    i = 0
    while i < len(s):
        c = s[i]
        if c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
        if depth == 0 and s.startswith(sep, i):
            out.append(cur); cur = ''; i += len(sep); continue
        cur += c; i += 1
    out.append(cur)
    return out


def norm(q):
    return re.sub(r'\s+', ' ', q).strip()


def rewrite_prelude(pre):
    new = pre
    for old, rep in RENAME.items():
        new = re.sub(r'\(\s*' + re.escape(old) + r'\s*:', '(' + rep + ':', new)
    if new == pre:
        return pre
    queries, seen = [], set()
    for q in split_top(new, ','):
        terms, tseen = [], set()
        for t in split_top(q, ' and '):
            k = norm(t)
            if k not in tseen:
                tseen.add(k); terms.append(t.strip())
        q2 = ' and '.join(terms)
        k = norm(q2)
        if k not in seen:
            seen.add(k); queries.append(q2)
    lead = pre[:len(pre) - len(pre.lstrip())]
    return lead + ', '.join(queries) + ' '


def block_end(s, open_brace):
    depth, i = 0, open_brace
    while i < len(s):
        if s.startswith('/*', i):
            i = s.index('*/', i) + 2; continue
        if s[i] == '{':
            depth += 1
        elif s[i] == '}':
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    raise ValueError('unbalanced braces')


def rewrite(text):
    out, pos, changes = [], 0, 0
    for m in MEDIA.finditer(text):
        if m.start() < pos:
            continue
        pre = m.group(1)
        if any(re.search(r'\(\s*' + re.escape(f) + r'\b', pre) for f in DROP):
            end = block_end(text, m.end() - 1)
            start = text.rfind('\n', 0, m.start()) + 1
            if text[end:end + 2] == '\r\n':
                end += 2
            elif text[end:end + 1] == '\n':
                end += 1
            out.append(text[pos:start]); pos = end; changes += 1
            continue
        new = rewrite_prelude(pre)
        if new != pre:
            out.append(text[pos:m.start(1)]); out.append(new); pos = m.end(1); changes += 1
    out.append(text[pos:])
    return ''.join(out), changes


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
            if n:
                total += n
                print(f'{n:3d}  {os.path.relpath(p, args[0])}')
                if not dry:
                    with open(p, 'wb') as fh:
                        fh.write(new.encode('utf-8'))
    print(f'{total} @media blocks changed')


if __name__ == '__main__':
    main()
