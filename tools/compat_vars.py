# usage: python3 -I tools/compat_vars.py <map file: "old new" per line> <CCSS current/>
# Follows renamed Firefox custom properties while keeping the old names working
# for older Firefox versions (procedure 5.4):
#   var(--old ...)   ->  var(--new, var(--old ...))
#   --old: value;    ->  --old: value;  plus a following line  --new: value;
# Re-running it changes nothing. A definition that does not sit alone on its
# line is reported and left as is, to be edited by hand.
import os, re, sys

pairs = [l.split() for l in open(sys.argv[1], encoding='utf-8')
         if l.strip() and not l.startswith('#')]
m = dict(pairs)
name_rx = '|'.join(re.escape(o) for o in sorted(m, key=len, reverse=True))
var_rx = re.compile(r'var\(\s*(' + name_rx + r')(?![\w-])')
def_rx = re.compile(r'^(\s*)(' + name_rx + r')(\s*:.*)$')
anydef_rx = re.compile(r'(?<![\w(-])(' + name_rx + r')\s*:')


def wrap_uses(t):
    out, i, n = [], 0, 0
    while True:
        mo = var_rx.search(t, i)
        if not mo:
            out.append(t[i:])
            return ''.join(out), n
        s = mo.start()
        new = m[mo.group(1)]
        depth, j = 0, s + 3
        while True:
            c = t[j]
            if c == '(':
                depth += 1
            elif c == ')':
                depth -= 1
                if depth == 0:
                    break
            j += 1
        prefix = 'var(' + new + ', '
        if t[:s].endswith(prefix):  # already wrapped
            out.append(t[i:j + 1])
        else:
            out.append(t[i:s])
            body, k = wrap_uses(t[mo.end():j])
            out.append(prefix + t[s:mo.end()] + body + ')' + ')')
            n += 1 + k
        i = j + 1


def add_defs(t, path):
    lines = t.split('\n')
    res, n = [], 0
    for idx, line in enumerate(lines):
        res.append(line)
        mo = def_rx.match(line)
        if mo:
            new = m[mo.group(2)]
            nxt = lines[idx + 1] if idx + 1 < len(lines) else ''
            if re.match(r'\s*' + re.escape(new) + r'\s*:', nxt):
                continue
            res.append(mo.group(1) + new + mo.group(3))
            n += 1
        elif anydef_rx.search(line):
            print('not alone on its line, left as is:', path, idx + 1, file=sys.stderr)
    return '\n'.join(res), n


total = 0
for d, _, fs in os.walk(sys.argv[2]):
    for f in sorted(fs):
        if not f.endswith('.css'):
            continue
        p = os.path.join(d, f)
        t = open(p, encoding='utf-8', newline='').read()
        t2, a = wrap_uses(t)
        t2, b = add_defs(t2, p)
        if t2 != t:
            open(p, 'w', encoding='utf-8', newline='').write(t2)
            total += a + b
            print(p, 'uses', a, 'defs', b)
print('changed', total)
