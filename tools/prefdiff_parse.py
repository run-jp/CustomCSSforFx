# parse(firefox.js) -> (release defaults, nightly defaults); shared by prefdiff.py,
# prefledger.py and pref_resolve.py.
# The #if / #ifdef / #ifndef / #elif / #else conditions are evaluated for a release build
# (NIGHTLY_BUILD and EARLY_BETA_OR_EARLIER undefined, RELEASE_OR_BETA defined) and for a
# Nightly build (the reverse), with !, &&, || and parentheses. Other symbols (platforms,
# MOZ_* features) are unknown: a branch that depends only on them applies to both builds,
# as before. Before 2026-12-04 a condition counted as "Nightly" whenever it named
# NIGHTLY_BUILD, so `#if !defined(NIGHTLY_BUILD)` was read the wrong way round (review).
# A condition that cannot be parsed leaves the prefs under it out of the result of the
# build that had to read it, and UNRESOLVED names them as (pref, build); the other build
# keeps its value when it was decided without that condition.
import re

ENVS = {
    'release': {'NIGHTLY_BUILD': False, 'EARLY_BETA_OR_EARLIER': False, 'RELEASE_OR_BETA': True},
    'nightly': {'NIGHTLY_BUILD': True, 'EARLY_BETA_OR_EARLIER': True, 'RELEASE_OR_BETA': False},
}
UNRESOLVED = []


class _Bad(Exception):
    pass


def _tokens(s):
    s = re.sub(r'//.*|/\*.*?\*/', ' ', s)
    out = re.findall(r'\s*(defined|&&|\|\||!|\(|\)|[A-Za-z_]\w*|\d+)', s)
    if re.sub(r'\s+', '', ''.join(out)) != re.sub(r'\s+', '', s):
        raise _Bad(s)
    return out


def _and(a, b):
    if a is False or b is False:
        return False
    return True if a is True and b is True else None


def _or(a, b):
    if a is True or b is True:
        return True
    return False if a is False and b is False else None


def evaluate(expr, env):
    """True / False, or None when it depends on a symbol env does not know. Raises _Bad."""
    t = _tokens(expr)
    i = [0]

    def peek():
        return t[i[0]] if i[0] < len(t) else None

    def take(x=None):
        tok = peek()
        if tok is None or (x and tok != x):
            raise _Bad(expr)
        i[0] += 1
        return tok

    def orx():
        v = andx()
        while peek() == '||':
            take()
            v = _or(v, andx())
        return v

    def andx():
        v = unary()
        while peek() == '&&':
            take()
            v = _and(v, unary())
        return v

    def unary():
        tok = take()
        if tok == '!':
            v = unary()
            return None if v is None else not v
        if tok == '(':
            v = orx()
            take(')')
            return v
        if tok == 'defined':
            if peek() == '(':
                take()
                name = take()
                take(')')
            else:
                name = take()
            return env.get(name)
        if tok.isdigit():
            return tok != '0'
        if re.match(r'[A-Za-z_]', tok):
            return env.get(tok)
        raise _Bad(expr)

    v = orx()
    if peek() is not None:
        raise _Bad(expr)
    return v


def parse(path):
    del UNRESOLVED[:]
    res = {'release': {}, 'nightly': {}}
    stack = []  # per #if: {'conds': [condition of each branch so far], 'else': bool}
    for line in open(path, encoding='utf-8', errors='replace'):
        s = line.strip()
        m = re.match(r'#(ifdef|ifndef|if)\s+(.*)', s)
        if m:
            kind, c = m.group(1), m.group(2).strip()
            c = 'defined(%s)' % c if kind == 'ifdef' else '!defined(%s)' % c if kind == 'ifndef' else c
            stack.append({'conds': [c], 'else': False})
            continue
        if s.startswith('#elif') and stack:
            stack[-1]['conds'].append(s[5:].strip())
            continue
        if s.startswith('#else') and stack:
            stack[-1]['else'] = True
            continue
        if s.startswith('#endif') and stack:
            stack.pop()
            continue
        m = re.match(r'(?:sticky_)?pref\("([^"]+)",\s*(.*?)\);', s)
        if not m:
            continue
        k, v = m.group(1), m.group(2)
        # each build on its own: a condition that only one build has to read (an #elif after
        # a branch the other build already took) leaves the other build's value (review, 2026-12-04)
        for name, env in ENVS.items():
            try:
                if all(_active(f, env) for f in stack):
                    res[name][k] = v
            except _Bad:
                if (k, name) not in UNRESOLVED:
                    UNRESOLVED.append((k, name))
                res[name].pop(k, None)
    return res['release'], res['nightly']


def _active(frame, env):
    # the current branch applies unless it is decided false, or an earlier branch of the
    # same #if is decided true; a branch that is unknown here (platform symbols) applies
    conds = frame['conds']
    prior = conds if frame['else'] else conds[:-1]
    if any(evaluate(c, env) is True for c in prior):
        return False
    return frame['else'] or evaluate(conds[-1], env) is not False


if __name__ == '__main__':
    import tempfile
    import os
    js = '''pref("a", false);
#if !defined(NIGHTLY_BUILD)
pref("b", false);
#else
pref("b", true);
#endif
#ifdef NIGHTLY_BUILD
pref("c", true);
#else
pref("c", false);
#endif
#if defined(XP_WIN) && defined(EARLY_BETA_OR_EARLIER)
pref("d", true);
#endif
#ifdef XP_MACOSX
pref("e", 1);
#elif defined(NIGHTLY_BUILD)
pref("e", 2);
#else
pref("e", 3);
#endif
#if NIGHTLY_BUILD ==
pref("f", true);
#endif
#ifdef NIGHTLY_BUILD
pref("g", true);
#elif FOO ==
pref("g", 1);
#else
pref("g", false);
#endif
'''
    fd, p = tempfile.mkstemp(suffix='.js')
    with os.fdopen(fd, 'w') as f:
        f.write(js)
    r, n = parse(p)
    os.remove(p)
    print('release', r)
    print('nightly', n)
    print('unresolved', UNRESOLVED)
