#!/usr/bin/env python3
"""Replace rules for the tab strip's post-tabs titlebar spacer with rules for the flexible space.

  python3 -I tools/post_tabs_spring.py <CCSS current/>

Firefox 155 removed <hbox class="titlebar-spacer" type="post-tabs"> from #TabsToolbar and puts a
flexible space (toolbarspring, min-width 28px) before the all-tabs button instead. A module that
hid the spacer or set its width to 0 gets the same look from a flexible space that neither grows
nor keeps a minimum width, so the tabs take all the room. Customize mode keeps Firefox's own sizes.
The selector for the spacer is removed from its selector list (a rule left without selectors is
removed), and the rule for the flexible space is added after that rule. Keeps line endings.
"""
import os
import re
import sys

SPRING = '#main-window:not([customizing]) #TabsToolbar toolbarspring {{{nl}  flex: 0 0 0 !important;{nl}  min-width: 0 !important;{nl}}}'
# a selector that names the post-tabs spacer inside the tab strip
DEAD = re.compile(r'.*#TabsToolbar.*\[type="post-tabs"\].*', re.S)


def split_top(s):
    """Split a selector list at the commas outside parentheses."""
    parts, depth, cur = [], 0, ''
    for ch in s:
        depth += (ch == '(') - (ch == ')')
        if ch == ',' and depth == 0:
            parts.append(cur)
            cur = ''
        else:
            cur += ch
    return parts + [cur]


root = sys.argv[1]
for d, _, fs in os.walk(root):
    for f in sorted(fs):
        if not f.endswith('.css'):
            continue
        p = os.path.join(d, f)
        t = open(p, 'rb').read().decode('utf-8')
        nl = '\r\n' if '\r\n' in t else '\n'
        out, pos, n = [], 0, 0
        for m in re.finditer(r'([^{}]*)\{([^{}]*)\}', t):
            sels = split_top(m.group(1))
            keep = [s for s in sels if not DEAD.fullmatch(s.strip())]
            if len(keep) == len(sels):
                continue
            head = m.group(1)
            lead = head[:len(head) - len(head.lstrip())]
            out.append(t[pos:m.start()])
            if keep:
                sel = ','.join(keep).strip()
                out.append(f'{lead}{sel} {{{m.group(2)}}}{nl}{nl}{SPRING.format(nl=nl)}')
            else:
                out.append(lead + SPRING.format(nl=nl))
            pos = m.end()
            n += 1
        if n:
            out.append(t[pos:])
            open(p, 'wb').write(''.join(out).encode('utf-8'))
            print(f'{os.path.relpath(p, root)}: {n} rule(s)')
