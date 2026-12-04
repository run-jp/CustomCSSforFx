# Fx143: menu icons are drawn with `content: var(--menuitem-icon)` on `.menu-icon`.
# A relative url() inside a custom property is resolved against the style sheet
# that uses var() (Firefox's own menu.css, chrome://global/...), not the one that
# sets it, so `--menuitem-icon: url("./../../image/x.png")` from userChrome.css
# points to a file that does not exist and the icon disappears.
#
# This script replaces every `--menuitem-icon: <value>;` declaration with a rule
# right after the enclosing rule (same nesting level):
#
#   :is(<selector>) > .menu-icon,
#   :is(<selector>).menu-icon {
#     content: <value>;
#   }
#
# url() in `content` is resolved against the CCSS file. `:is()` is forgiving, so
# selectors that cannot match an element (pseudo-elements) are simply dropped.
# Rule preludes with CSS nesting (`&`) keep working because the new rule sits in
# the same parent.
#
#   python3 -I tools/menuicon_content.py current/css [--dry-run]
import argparse
import os
import re

DECL = re.compile(r'(?m)^[ \t]*--menuitem-icon\s*:\s*(?P<v1>[^;{}]+?)\s*;[ \t]*\r?\n'  # own line (removed with it)
                  r'|[ \t]+--menuitem-icon\s*:\s*(?P<v2>[^;{}]+?)\s*;')                # or after another declaration


def blocks_and_comments(t):
    """Blocks as dicts {open, close, prelude} and comments as (start, end)."""
    blocks, comments, stack = [], [], []
    prelude_start, i, n = 0, 0, len(t)
    while i < n:
        c = t[i]
        if c == '/' and i + 1 < n and t[i + 1] == '*':
            e = t.find('*/', i + 2)
            if e < 0:
                e = n - 2
            comments.append((i, e + 2))
            i = e + 2
            continue
        if c in '"\'':
            j = i + 1
            while j < n and t[j] != c:
                if t[j] == '\\':
                    j += 1
                j += 1
            i = j + 1
            continue
        if c == '{':
            stack.append({'open': i, 'prelude': t[prelude_start:i]})
            prelude_start = i + 1
        elif c == '}':
            b = stack.pop()
            b['close'] = i
            blocks.append(b)
            prelude_start = i + 1
        elif c == ';':
            prelude_start = i + 1
        i += 1
    return blocks, comments


def rewrite(path, t):
    nl = '\r\n' if '\r\n' in t else '\n'
    blocks, comments = blocks_and_comments(t)
    edits = []  # (at, length, text)
    for m in DECL.finditer(t):
        if any(s <= m.start() < e for s, e in comments):
            continue  # commented out: leave as is
        inner = [b for b in blocks if b['open'] < m.start() < b['close']]
        if not inner:
            raise SystemExit(f'{path}: --menuitem-icon outside a rule at {m.start()}')
        inner = max(inner, key=lambda b: b['open'])
        sel = re.sub(r'/\*.*?\*/', '', inner['prelude'], flags=re.S).strip()
        if sel.startswith('@'):
            raise SystemExit(f'{path}: --menuitem-icon directly inside {sel}')
        sel = ' '.join(x.strip() for x in re.split(r'\r?\n', sel))
        # indentation of the rule = indentation of the line holding '{'
        line_start = t.rfind('\n', 0, max(inner['open'] - 1, 0) + 1) + 1
        ind = re.match(r'[ \t]*', t[line_start:]).group(0)
        val = m.group('v1') if m.group('v1') is not None else m.group('v2')
        rule = f'{nl}{ind}:is({sel}) > .menu-icon,{nl}{ind}:is({sel}).menu-icon {{{nl}{ind}  content: {val};{nl}{ind}}}'
        edits.append((m.start(), len(m.group(0)), ''))
        edits.append((inner['close'] + 1, 0, rule))
    # apply from the end; several declarations in one block keep their rules in source order after that block
    for at, ln, text in sorted(edits, key=lambda e: (e[0], edits.index(e)), reverse=True):
        t = t[:at] + text + t[at + ln:]
    return t, len(edits) // 2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('root', help='folder to rewrite, e.g. current/css')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    files = decls = 0
    for d, _, names in os.walk(a.root):
        for f in sorted(names):
            if not f.endswith('.css'):
                continue
            p = os.path.join(d, f)
            with open(p, encoding='utf-8-sig', newline='') as fh:
                t = fh.read()
            if '--menuitem-icon' not in t:
                continue
            t2, n = rewrite(p, t)
            decls += n
            if not a.dry_run:
                with open(p, 'w', encoding='utf-8', newline='') as fh:
                    fh.write(t2)
            files += 1
    print(f'{decls} declarations in {files} files')


if __name__ == '__main__':
    main()
