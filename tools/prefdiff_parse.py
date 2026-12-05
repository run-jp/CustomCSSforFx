# parse(firefox.js) -> (release defaults, nightly defaults); shared by prefdiff.py,
# prefledger.py and pref_resolve.py.
# The #if / #ifdef / #ifndef / #elif / #else conditions are evaluated for a release build
# (NIGHTLY_BUILD and EARLY_BETA_OR_EARLIER undefined, RELEASE_OR_BETA defined) and for a
# Nightly build (the reverse), with !, &&, || and parentheses. Other symbols (platforms,
# MOZ_* features) are unknown: a pref is evaluated for every true/false combination of the
# ones its branches name, and has a default only when all combinations give the same value;
# otherwise it is listed in UNRESOLVED (since 2026-12-05; before, the branch written last
# won, so '#ifdef XP_WIN true' / '#else false' read as false). Before 2026-12-04 a condition counted as "Nightly" whenever it named
# NIGHTLY_BUILD, so `#if !defined(NIGHTLY_BUILD)` was read the wrong way round (review).
# A line under a condition that cannot be parsed may or may not apply, in the build that
# has to read that condition: the pref is unresolved there unless a later line that surely
# applies sets it (an unconditional pref() after the #if). The other build keeps its value
# when it was decided without that condition. UNRESOLVED names (pref, build).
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
    # Every pref(...) line is kept with the #if branches it sits in. Afterwards each pref is
    # evaluated per build for every true/false combination of the symbols the build does not
    # know (XP_WIN, MOZ_WIDGET_GTK, MOZ_* ...) that its branches name: the last line that
    # applies wins. When every combination ends with the same value, that is the default;
    # when they differ (or some combination sets nothing), the default depends on the
    # platform or a feature, and the pref is left out of the result and listed in UNRESOLVED,
    # instead of taking whichever branch came last (review, 2026-12-05: '#ifdef XP_WIN true' /
    # '#ifndef XP_WIN false' gave on or off by the order they were written in).
    writes = {}  # pref -> [(branches, value)]; branches: ((conditions, else?), ...)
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
        writes.setdefault(m.group(1), []).append(
            (tuple((tuple(f['conds']), f['else']) for f in stack), m.group(2)))
    for k, ws in writes.items():
        syms = set()
        for branches, _ in ws:
            for conds, _ in branches:
                for c in conds:
                    syms |= set(re.findall(r'[A-Za-z_]\w*', re.sub(r'//.*|/\*.*?\*/', ' ', c))) - {'defined'}
        # each build on its own: a condition that only one build has to read (an #elif after
        # a branch the other build already took) leaves the other build's value (review, 2026-12-04)
        for name, env in ENVS.items():
            unknown = sorted(syms - set(env))
            if len(unknown) > 10:  # too many to try; never seen in firefox.js
                UNRESOLVED.append((k, name))
                continue
            ends = set()
            for bits in range(2 ** len(unknown)):
                e = dict(env, **{s: bool(bits >> i & 1) for i, s in enumerate(unknown)})
                # the values the pref may hold so far. A line under a condition that cannot
                # be parsed may or may not apply: its value joins the possible ones. A line
                # that surely applies replaces them all, so an unconditional pref() after an
                # unparsable #if still decides the value (review, 2026-12-05: it stayed
                # unresolved in both builds)
                now = {_UNSET}
                for branches, v in ws:
                    a = _applies(branches, e)
                    if a is True:
                        now = {v}
                    elif a is None:
                        now = now | {v}
                ends |= now
            if len(ends) == 1 and _UNSET not in ends:
                res[name][k] = ends.pop()
            elif ends != {_UNSET}:
                UNRESOLVED.append((k, name))
    return res['release'], res['nightly']


_UNSET = object()


def _applies(branches, env):
    # True / False, or None when it depends on a condition that cannot be parsed. A branch
    # that is surely not taken decides False even if another one cannot be parsed.
    unknown = False
    for c, el in branches:
        try:
            if not _active(c, el, env):
                return False
        except _Bad:
            unknown = True
    return None if unknown else True


def _active(conds, is_else, env):
    # whether the last branch of an #if (conditions of its branches so far) is taken. Earlier
    # conditions are read in order and only until one is true, so a condition after the branch
    # the build takes is never read (an unparsable #elif there does not matter)
    for c in (conds if is_else else conds[:-1]):
        if evaluate(c, env):
            return False
    return True if is_else else bool(evaluate(conds[-1], env))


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
#ifdef XP_WIN
pref("h", true);
#else
pref("h", true);
#endif
#ifdef XP_WIN
pref("i", true);
#endif
#ifndef XP_WIN
pref("i", false);
#endif
pref("j", false);
#if defined(MOZ_WIDGET_GTK)
pref("j", true);
#endif
#ifdef XP_MACOSX
pref("k", 1);
#endif
#if FOO ==
pref("l", false);
#endif
pref("l", true);
pref("m", true);
#if BAR ==
pref("m", false);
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
