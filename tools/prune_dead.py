# usage: python3 -I tools/prune_dead.py <token list> <CCSS current/> [--dry] [--force] [--decl]
# Removes rules for names that the target Firefox version no longer has (a release supports only
# its own Firefox version; procedure 1). The token list has one "kind name" per line:
#   name <id or class>   class <class only>   attr <attribute>   elem <element>   var <--custom-property>
# (class: for a name that is still an id, from deadcheck.py --kind)
# (make it with deadcheck.py and check each name against the Firefox tree first: some ids are built
# at run time, e.g. about:addons' "category-${name}").
# What it changes, keeping the file's other text and line endings:
#  - a selector in a selector list that names a dead token is dropped; a rule with no selector left
#    is removed with its block
#  - var(--live, var(--dead)) -> var(--live); var(--dead, <value>) -> <value>
# What it only reports (needs a person, since dropping them can change specificity or the cascade):
#  - a dead token inside :not() / :has(), or inside :is() when dropping it lowers the specificity
#    (--force drops those too: :not(<dead>) goes, :is() loses the dead arguments; check on screen)
#  - var(--dead) without a fallback, and declarations that set a dead custom property
#    (--decl removes such a declaration when it has a line of its own)
import os, re, sys

KIND = {'name': lambda n: r'(?:#|\.)' + re.escape(n) + r'(?![\w-])',
        'class': lambda n: r'\.' + re.escape(n) + r'(?![\w-])',
        'attr': lambda n: r'\[\s*' + re.escape(n) + r'(?![\w-])',
        'elem': lambda n: r'(?<![\w#.\[-])' + re.escape(n) + r'(?![\w-])'}


def load(path):
    pats, dead_vars = [], set()
    for l in open(path, encoding='utf-8'):
        if not l.strip() or l.startswith('#'):
            continue
        k, n = l.split()
        if k == 'var':
            dead_vars.add(n)
        else:
            pats.append(KIND[k](n))
    return re.compile('|'.join(pats)) if pats else None, dead_vars


def split_top(s, sep=','):
    """split at top-level separators (not inside (), [] or strings); keep the pieces' text"""
    out, depth, cur, q = [], 0, '', None
    for ch in s:
        if q:
            cur += ch
            if ch == q:
                q = None
            continue
        if ch in '"\'':
            q = ch
        elif ch in '([':
            depth += 1
        elif ch in ')]':
            depth -= 1
        if ch == sep and depth == 0:
            out.append(cur); cur = ''
        else:
            cur += ch
    out.append(cur)
    return out


def in_functional(sel, m):
    """is match m inside :is( :where( :not( :has( ?"""
    depth_fn = []
    i = 0
    while i < m.start():
        mm = re.match(r':(is|where|not|has|-moz-any)\(', sel[i:])
        if mm:
            depth_fn.append(True); i += mm.end(); continue
        if sel[i] == '(':
            depth_fn.append(False)
        elif sel[i] == ')' and depth_fn:
            depth_fn.pop()
        i += 1
    return any(depth_fn)


def spec(sel):
    """rough specificity (ids, classes/attributes/pseudo-classes, types) of a compound selector list item"""
    s = re.sub(r'\([^()]*\)', '', sel)
    ids = len(re.findall(r'#[\w-]', s))
    cls = len(re.findall(r'\.[\w-]|\[|(?<!:):(?!:)[\w-]', s))
    typ = len(re.findall(r'(?:^|[\s>+~])[a-zA-Z][\w-]*', s))
    return (ids, cls, typ)


def prune_is(sel, rx):
    """drop dead arguments of :is() / :where() when the specificity stays the same; return the new
    selector, or None when an :is()/:where() is left with no argument"""
    out, i = '', 0
    while True:
        m = re.compile(r':(is|where|-moz-any)\(').search(sel, i)
        if not m:
            return out + sel[i:]
        d, j = 1, m.end()
        while j < len(sel) and d:
            d += {'(': 1, ')': -1}.get(sel[j], 0); j += 1
        args = split_top(sel[m.end():j - 1])
        new_args = []
        for a in args:
            inner = prune_is(a, rx)
            if inner is None or any(not in_functional(inner, mm) for mm in rx.finditer(inner)):
                continue
            new_args.append(inner)
        if not new_args:
            return None
        if not FORCE and m.group(1) != 'where' and max(spec(a) for a in new_args) != max(spec(a) for a in args):
            new_args = args   # specificity would change: leave it to a person
        inner_text = ','.join(a if k else a.lstrip() for k, a in enumerate(new_args))
        out += sel[i:m.end()] + inner_text + ')'
        i = j


def blocks(text):
    """yield (prelude_start, prelude_end, block_end) for every rule, nested ones too, skipping comments"""
    res, stack, i, start = [], [], 0, 0
    n = len(text)
    while i < n:
        if text.startswith('/*', i):
            j = text.find('*/', i + 2); i = n if j < 0 else j + 2; continue
        ch = text[i]
        if ch in '"\'':
            j = i + 1
            while j < n and text[j] != ch:
                j += 2 if text[j] == '\\' else 1
            i = j + 1; continue
        if ch == '{':
            stack.append((start, i)); start = i + 1
        elif ch == '}':
            ps, pe = stack.pop(); res.append((ps, pe, i + 1)); start = i + 1
        elif ch == ';':
            start = i + 1
        i += 1
    return res


def prelude_span(text, ps, pe):
    """skip leading whitespace and comments of a prelude"""
    while True:
        m = re.match(r'\s*/\*.*?\*/', text[ps:pe], re.S)
        if not m:
            break
        ps += m.end()
    ws = len(text[ps:pe]) - len(text[ps:pe].lstrip())
    return ps + ws, pe


def fix_vars(text, dead_vars, report, where):
    def repl(m):
        name, rest = m.group(1), m.group(2)
        return m.group(0)
    # var(--live, var(--dead))  ->  var(--live)
    def outer(s):
        changed = True
        while changed:
            changed = False
            for m in re.finditer(r'var\(\s*(--[\w-]+)\s*,', s):
                # find the matching paren of this var(
                d, j = 1, m.end()
                while j < len(s) and d:
                    d += {'(': 1, ')': -1}.get(s[j], 0); j += 1
                fb = s[m.end():j - 1].strip()
                name = m.group(1)
                inner = re.fullmatch(r'var\(\s*(--[\w-]+)\s*\)', fb)
                if name in dead_vars:
                    s = s[:m.start()] + fb + s[j:]; changed = True; break
                if inner and inner.group(1) in dead_vars:
                    s = s[:m.start()] + f'var({name})' + s[j:]; changed = True; break
        return s
    text = outer(text)
    for v in dead_vars:
        for m in re.finditer(r'var\(\s*' + re.escape(v) + r'\s*\)', text):
            report.append(f'{where}: var({v}) without a fallback at offset {m.start()}')
        if DECL:  # a declaration on a line of its own goes with its line
            text = re.sub(r'(?m)^[ \t]*' + re.escape(v) + r'\s*:[^;{}\n]*;[ \t]*\r?\n', '', text)
        for m in re.finditer(r'(?<![\w-])' + re.escape(v) + r'\s*:', text):
            report.append(f'{where}: sets {v}')
    return text


def prune(text, rx, dead_vars, where, report):
    if rx:
        # innermost/last first so offsets stay valid
        for ps, pe, be in sorted(blocks(text), key=lambda b: -b[0]):
            s, e = prelude_span(text, ps, pe)
            pre = text[s:e]
            if pre.lstrip().startswith('@') or not rx.search(pre):
                continue
            sels = split_top(pre)
            keep, flagged = [], False
            for sel in sels:
                if rx.search(sel) and FORCE:
                    # :not() of dead names only is always true: drop it (the specificity goes down)
                    sel = re.sub(r':not\(([^()]*)\)', lambda m: '' if all(rx.search(x) for x in split_top(m.group(1))) else m.group(0), sel)
                if rx.search(sel):
                    p = prune_is(sel, rx)
                    if p is None:
                        continue        # an :is() of dead names only: the selector matches nothing
                    sel = p
                ms = list(rx.finditer(sel))
                if not ms:
                    keep.append(sel); continue
                if not all(in_functional(sel, m) for m in ms):
                    continue            # a dead name outside :not()/:has(): the selector matches nothing
                report.append(f'{where}: inside :not/:has (or :is with a specificity change): {sel.strip()}')
                keep.append(sel); flagged = True
            if keep == sels:
                continue
            if not keep:
                # remove the rule and the whitespace before it back to the previous line end
                ls = text.rfind('\n', 0, s) + 1
                start = ls if not text[ls:s].strip() else s
                end = be
                m = re.match(r'[ \t]*\r?\n', text[end:])
                if m and start == ls:
                    end += m.end()
                text = text[:start] + text[end:]
            else:
                first_ws = re.match(r'\s*', sels[0]).group(0)
                keep[0] = first_ws + keep[0].lstrip()
                new = ','.join(keep)
                # keep the whitespace that preceded "{"
                tail = re.search(r'\s*$', pre).group(0)
                new = new.rstrip() + tail
                text = text[:s] + new + text[e:]
    return fix_vars(text, dead_vars, report, where)


FORCE = '--force' in sys.argv
DECL = '--decl' in sys.argv


def main():
    rx, dead_vars = load(sys.argv[1])
    root, dry = sys.argv[2], '--dry' in sys.argv
    report, changed = [], []
    for d, _, fs in os.walk(root):
        for fn in sorted(fs):
            if not fn.endswith('.css'):
                continue
            p = os.path.join(d, fn)
            raw = open(p, 'rb').read()
            bom = raw.startswith(b'\xef\xbb\xbf')
            t = raw.decode('utf-8-sig')
            rel = os.path.relpath(p, root).replace(os.sep, '/')
            new = prune(t, rx, dead_vars, rel, report)
            if new != t:
                changed.append(rel)
                if not dry:
                    open(p, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + new.encode('utf-8'))
    for r in report:
        print('REVIEW', r)
    print(f'{len(changed)} files changed')


main()
