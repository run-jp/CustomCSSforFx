# Partial evaluation of CSS media query lists, for pref_resolve.py.
# substitute(query, {'-moz-pref("x")': True, ...}) replaces the known conditions by their
# value and simplifies; the rest of the query is kept. Returns True / False when the whole
# list is decided, otherwise the simplified query text.
#   -moz-pref("a") or (not (-moz-platform: linux))   with a=off  ->  not (-moz-platform: linux)
#   -moz-pref("a") and (-moz-platform: windows)       with a=off  ->  False
# Before 2026-12-04 pref_resolve.py decided a whole @media block from the pref alone and
# ignored the rest of the condition, which dropped blocks that stay live through another
# branch (Firefox 143, -moz-pref("sidebar.revamp") or (not (-moz-platform: linux))).
# Anything it cannot parse is returned unchanged (as text), so the block is kept as is.
import re

# -moz-pref("name") as substitute() reads it: spaces inside the parentheses, either quote.
# Every tool that pulls pref names out of CSS uses this, so that the names found and the
# conditions resolved agree (review, 2026-12-05: -moz-pref( "x" ) was resolved when given
# by hand but not found by pref_resolve.py --release).
PREF_RE = re.compile(r'''-moz-pref\(\s*["']([^"']+)["']\s*\)''')


def pref_names(text):
    return set(PREF_RE.findall(text))

KEYWORDS = ('and', 'or', 'not', 'only')


class ParseError(Exception):
    pass


def _close(s, i):
    # s[i] == '('; index just after the matching ')'
    depth = 0
    q = None
    while i < len(s):
        ch = s[i]
        if q:
            if ch == '\\':
                i += 1
            elif ch == q:
                q = None
        elif ch in '"\'':
            q = ch
        elif ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    raise ParseError('unbalanced')


def _tokens(s):
    out = []
    i = 0
    while i < len(s):
        ch = s[i]
        if ch.isspace():
            i += 1
        elif ch == ',':
            out.append(('comma', ','))
            i += 1
        elif ch == '(':
            j = _close(s, i)
            out.append(('group', s[i + 1:j - 1]))
            i = j
        else:
            m = re.match(r'-?[A-Za-z_][\w-]*', s[i:])
            if not m:
                raise ParseError('unexpected %r' % ch)
            w = m.group(0)
            j = i + len(w)
            if j < len(s) and s[j] == '(':
                k = _close(s, j)
                out.append(('atom', s[i:k]))
                i = k
            elif w.lower() in KEYWORDS:
                out.append(('kw', w.lower()))
                i = j
            else:
                out.append(('atom', w))   # media type
                i = j
    return out


def _is_feature(inner):
    # "(name: value)", "(name)", "(400px < width)" are features; anything else in
    # parentheses is a nested condition
    depth = 0
    for ch in inner:
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        elif depth == 0 and ch in ':<>=':
            return True
    return bool(re.fullmatch(r'\s*-?[A-Za-z_][\w-]*\s*', inner))


class _P:
    def __init__(self, toks):
        self.t = toks
        self.i = 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else (None, None)

    def take(self):
        tok = self.peek()
        self.i += 1
        return tok

    def query_list(self):
        qs = [self.query()]
        while self.peek()[0] == 'comma':
            self.take()
            qs.append(self.query())
        if self.peek()[0] is not None:
            raise ParseError('trailing')
        return ('or', qs)

    def query(self):
        k, v = self.peek()
        if k == 'kw' and v in ('not', 'only'):
            nxt = self.t[self.i + 1] if self.i + 1 < len(self.t) else (None, None)
            if nxt[0] == 'atom' and '(' not in nxt[1]:   # "not screen and ...": negates the query
                self.take()
                e = self.expr()
                return ('not', e) if v == 'not' else e
        return self.expr()

    def expr(self):
        first = self.unary()
        op = None
        items = [first]
        while self.peek()[0] == 'kw' and self.peek()[1] in ('and', 'or'):
            o = self.take()[1]
            if op and o != op:
                raise ParseError('mixed and/or')
            op = o
            items.append(self.unary())
        return (op, items) if op else first

    def unary(self):
        k, v = self.take()
        if k == 'kw' and v == 'not':
            return ('not', self.unary())
        if k == 'atom':
            return ('atom', v)
        if k == 'group':
            if _is_feature(v):
                return ('atom', '(' + v + ')')
            sub = _P(_tokens(v))
            e = sub.expr()
            if sub.peek()[0] is not None:
                raise ParseError('trailing in group')
            return e
        raise ParseError('unexpected %r' % (v,))


def _simplify(n, known):
    kind = n[0]
    if kind == 'atom':
        key = re.sub(r'\s+', '', n[1]).replace("'", '"')
        return known.get(key, n)
    if kind == 'not':
        c = _simplify(n[1], known)
        return (not c) if isinstance(c, bool) else ('not', c)
    items = [_simplify(x, known) for x in n[1]]
    if kind == 'and':
        if any(x is False for x in items):
            return False
        items = [x for x in items if x is not True]
        if not items:
            return True
    else:
        if any(x is True for x in items):
            return True
        items = [x for x in items if x is not False]
        if not items:
            return False
    return items[0] if len(items) == 1 else (kind, items)


def _text(n, top=False):
    if n[0] == 'atom':
        return n[1]
    if n[0] == 'not':
        c = n[1]
        return 'not ' + (_text(c) if c[0] == 'atom' else '(' + _text(c) + ')')
    sep = ' and ' if n[0] == 'and' else (', ' if top else ' or ')
    return sep.join(_text(x) if x[0] == 'atom' or (top and n[0] == 'or') else '(' + _text(x) + ')'
                    for x in n[1])


def substitute(query, known):
    """known: {'-moz-pref("name")': bool}. Returns True, False or the simplified text."""
    known = {re.sub(r'\s+', '', k).replace("'", '"'): v for k, v in known.items()}
    try:
        # comments may sit anywhere in a condition (a review on 2026-12-04 put one inside
        # the Firefox 142 sidebar condition); they are dropped from the result
        tree = _P(_tokens(re.sub(r'/\*.*?\*/', ' ', query, flags=re.S))).query_list()
    except ParseError:
        return query
    r = _simplify(tree, known)
    if isinstance(r, bool):
        return r
    # a comma list keeps its commas only at the top
    return _text(r, top=(tree[0] == 'or' and len(tree[1]) > 1 and r[0] == 'or'))


if __name__ == '__main__':
    P = '-moz-pref("a")'
    for q, v in [('-moz-pref("a") or (not (-moz-platform: linux))', False),
                 ('-moz-pref("a") or (not (-moz-platform: linux))', True),
                 ('-moz-pref("a") and (-moz-platform: windows)', False),
                 ('-moz-pref("a") and (-moz-platform: windows)', True),
                 ('not -moz-pref("a")', False), ('not -moz-pref("a")', True),
                 ('(-moz-pref("a"))', True),
                 ('(not -moz-pref("a")) and (not -moz-pref("b"))', False),
                 ('(-moz-platform: macos), -moz-pref("a")', False),
                 ('screen and -moz-pref("a")', True),
                 ('-moz-pref("a", "x")', True)]:
        print('%-55s a=%-5s -> %r' % (q, v, substitute(q, {P: v})))
