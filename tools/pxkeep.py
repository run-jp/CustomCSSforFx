# usage: python3 -I tools/pxkeep.py <old Firefox tree> <new Firefox tree> [--write]
#
# Firefox replaces fixed values (px, em, numbers) with design tokens (var(--space-large),
# var(--icon-size), var(--opacity-deemphasized), ...). Most tokens are rem, so the size changes
# where the root font size is not the one the token was made for: 12px in the browser window and
# its dialogs, 15px in pages (16px -> var(--space-large) is 12px in the window). This tool compares
# the style sheets of the two trees and writes, for every declaration whose value became a token
# and whose size changed, the old value as !important, for the same selector and the same @media
# / @supports conditions. The old tree is the Firefox version whose look the fork keeps.
#
# Colors: a fixed color (no variable) that became a variable whose resolved value is not the same
# text is written back too, as the old color, when the rule names an id or a class of the element.
#
# Left out: declarations inside the Nova switch (-moz-pref("browser.nova.enabled"), handled by
# nova_classic.py), selectors with ::part(), :host or ::slotted() (user style sheets do not reach
# them that way), values whose numbers stay the same (only a color changed), circles that stay
# circles, old values that are only a variable whose value is not known, and the style sheets
# of SKIP. Variables of the old value that the new style
# sheet no longer defines are replaced by their old values. Other rules of the new style sheet
# that set the same property with a more precise selector (higher specificity, and in force
# whenever the rule is) are left out with :not(): Firefox's rule wins there. Where such a rule sets
# only a part of the property (margin-inline of a margin), its value is written back after the old one.
#
# Where a style sheet applies (PLACES): the browser window and the other chrome windows
# (userChrome.css, root 12px), or a page or dialog (userContent.css, in @-moz-document, with its
# root font size). Style sheets of shadow trees get a scope ('link[href$="/x.css"] ~'). A style
# sheet that is not in PLACES and not one of the browser window is listed as "not placed": add it.
#
# The selectors are in :where(): the options of the fork come later and win.
#
# Without --write the rules go to standard output. With --write they replace the part between
# "/* pxkeep.py: begin */" and "/* pxkeep.py: end */" of nova_classic_appearance_extra.css
# (chrome) and nova_classic_appearance_content_extra.css (pages).
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nova_classic import strip, parse, nest, split_list, NOVA, PAGE, SHADOW, ROOTS, PSEUDO_END  # noqa: E402

TOKEN = re.compile(r'var\(--(space|size|icon-size|font-size|opacity|border-width|dimension|border-radius)[-\w]*')
# macOS and Linux; tests; the tokens; the Smart Window (a window mode of its own, not a part of the look
# the fork keeps)
SKIP = re.compile(r'/(osx|linux)/|/test|design-system/dist/|/aiwindow/')
SIZE = re.compile(r'^--(space|size|icon-size|font-size|opacity|border-width|dimension|border-radius)')  # resolved
WRAP = 'link[href$="/{}"] ~'

# style sheet (regular expression) -> (target, @-moz-document condition, root font size, shadow tree)
# or a list of them
PLACES = [
    # the window opens it in the browser window's tab dialog (chrome), the settings in theirs (page)
    (r'browser/themes/shared/sanitizeDialog_v2\.css$',
     [('chrome', 'url("chrome://browser/content/sanitize_v2.xhtml")', 12, False),
      ('content', 'url("chrome://browser/content/sanitize_v2.xhtml")', 12, False)]),
    # a window of its own (chrome) or a dialog of the settings (page)
    (r'browser/themes/shared/migration/migration-dialog-window\.css$',
     [('chrome', 'url("chrome://browser/content/migration/migration-dialog-window.html")', 15, False),
      ('content', 'url("chrome://browser/content/migration/migration-dialog-window.html")', 15, False)]),
    (r'browser/themes/shared/migration/migration-wizard\.css$',
     [('chrome', 'url("chrome://browser/content/migration/migration-dialog-window.html")', 15, True),
      ('content', 'url("chrome://browser/content/migration/migration-dialog-window.html")', 15, True)]),
    (r'browser/themes/shared/privatebrowsing/', ('content', 'url-prefix("about:privatebrowsing")', 15, False)),
    (r'browser/themes/shared/aboutSessionRestore\.css$',
     ('content', 'url-prefix("about:sessionrestore"), url-prefix("about:welcomeback")', 15, False)),
    (r'browser/themes/shared/aboutTabCrashed\.css$', ('content', 'url-prefix("about:tabcrashed")', 15, False)),
    (r'browser/themes/shared/blockedSite\.css$', ('content', 'url-prefix("about:blocked")', 15, False)),
    (r'browser/components/enterprisepolicies/content/aboutPolicies\.css$',
     ('content', 'url-prefix("about:policies")', 15, False)),
    (r'browser/components/aboutlogins/content/aboutLogins\.css$', ('content', 'url-prefix("about:logins")', 15, False)),
    (r'toolkit/mozapps/extensions/content/aboutaddons\.css$', ('content', 'url-prefix("about:addons")', 15, False)),
    (r'browser/themes/shared/preferences/',
     ('content', 'url-prefix("about:preferences"), url-prefix("about:settings")', 15, False)),
    (r'browser/themes/shared/pageInfo\.css$', ('chrome', 'url("chrome://browser/content/pageinfo/pageInfo.xhtml")', 12, False)),
    # the Library window (bookmarks, history, downloads)
    (r'(organizer|allDownloadsView(\.inc)?)\.css$', ('chrome', None, 12, False)),
    (r'browser/themes/shared/UITour\.css$', ('chrome', None, 12, False)),
    (r'toolkit/themes/shared/pictureinpicture/player\.css$',
     ('chrome', 'url("chrome://global/content/pictureinpicture/player.xhtml")', 12, False)),
    (r'toolkit/content/widgets/', ('chrome', None, 12, True)),
]
OUT = {'chrome': 'current/css/generalui/nova_classic_appearance_extra.css',
       'content': 'current/css/generalui/nova_classic_appearance_content_extra.css'}


def rows(path):
    """{(conditions, selector, property): value}, {custom property: value} (any selector)"""
    items, _ = parse(strip(open(path, encoding='utf-8').read()))
    out, defs = {}, {}

    def walk(items, sels, conds):
        for it in items:
            if it[0] == 'decl':
                for s in sels or ['']:
                    out[(conds, s, it[1])] = it[2]
                if it[1].startswith('--'):
                    defs.setdefault(it[1], it[2])
            elif it[0] == 'block':
                pre = ' '.join(it[1].split())
                if pre.startswith(('@media', '@supports', '@container')):
                    walk(it[2], sels, conds + (pre,))
                elif pre.startswith('@layer'):
                    walk(it[2], sels, conds)
                elif pre.startswith('@'):
                    continue  # @keyframes, @font-face, @-moz-document
                else:
                    walk(it[2], nest(sels, pre), conds)
    walk(items, [], ())
    return out, defs


def tokens(tree):
    vals = {}
    d = os.path.join(tree, 'toolkit/themes/shared/design-system/dist')
    for f in ('tokens-shared.css', 'tokens-platform.css', 'tokens-brand.css'):
        p = os.path.join(d, f)
        if os.path.exists(p):
            for m in re.finditer(r'(--[\w-]+)\s*:\s*([^;{}]+);', strip(open(p, encoding='utf-8').read())):
                vals.setdefault(m.group(1), ' '.join(m.group(2).split()))
    return vals


THEMES = ('browser/themes', 'toolkit/themes')
_DEFS = {}


def tree_defs(tree):
    """{variable: value} of every style sheet of the Windows and shared themes (Windows first)"""
    if tree not in _DEFS:
        vals = {}
        for top in THEMES:
            for sub in ('windows', 'shared'):
                for d, _, fs in os.walk(os.path.join(tree, top, sub)):
                    for f in sorted(fs):
                        if f.endswith('.css'):
                            text = strip(open(os.path.join(d, f), encoding='utf-8').read())
                            for m in re.finditer(r'(--[\w-]+)\s*:\s*([^;{}]+);', text):
                                vals.setdefault(m.group(1), ' '.join(m.group(2).split()))
        _DEFS[tree] = vals
    return _DEFS[tree]


def size(val, toks, root, depth=0):
    """the value with variables resolved, rem turned into px and calc() of px worked out"""
    if depth > 8:
        return val
    def var(m):  # sizes: the size tokens and the variables whose value is a length or a number
        if m.group(1) not in toks:
            return m.group(0)
        r = size(toks[m.group(1)], toks, root, depth + 1)
        return r if SIZE.search(m.group(1)) or re.fullmatch(r'(calc|px|rem|em|%|[-+*/\d.\s()])+', r) else m.group(0)
    v = re.sub(r'var\((--[\w-]+)\)', var, val)
    v = re.sub(r'(-?[\d.]+)rem\b', lambda m: f'{float(m.group(1)) * root:g}px', v)
    for _ in range(4):
        v = re.sub(r'calc\(([-+*/\d.\spx()]+)\)', calc, v)
    return v


COLOR_PROP = re.compile(r'(^|-)(color|fill|stroke|background|border|outline|box-shadow)(-|$)')


def resolve(val, toks, depth=0):
    """the value with every known variable resolved"""
    if depth > 8:
        return val
    return re.sub(r'var\((--[\w-]+)\)', lambda m: resolve(toks[m.group(1)], toks, depth + 1)
                  if m.group(1) in toks else m.group(0), val)


def norm(val):
    return ' '.join(val.lower().replace(', ', ',').split())


def calc(m):
    e = m.group(1)
    try:
        r = eval(e.replace('px', ''), {'__builtins__': {}})
    except Exception:
        return m.group(0)
    return f'{r:g}' + ('px' if 'px' in e else '')


def numbers(val):
    """the numbers of a value, without colors and the variables left in it"""
    return re.findall(r'-?[\d.]+(?:px|em|%)?', re.sub(r'#[\da-fA-F]+|var\([^()]*\)|rgba?\([^()]*\)', '', val))


def place(f):
    for pat, p in PLACES:
        if re.search(pat, f):
            return p
    if f.startswith(('browser/themes/', 'toolkit/themes/')) and not PAGE.search(f) and not SHADOW.search(f):
        return ('chrome', None, 12, False)
    return None


def changed(old, new):
    files = []
    for r in ROOTS + ['toolkit/content/widgets', 'toolkit/mozapps', 'browser/components']:
        for dp, dn, fn in os.walk(os.path.join(new, r)):
            for n in fn:
                p = os.path.relpath(os.path.join(dp, n), new).replace(os.sep, '/')
                if n.endswith('.css') and not SKIP.search('/' + p) and os.path.exists(os.path.join(old, p)):
                    if open(os.path.join(old, p), 'rb').read() != open(os.path.join(new, p), 'rb').read():
                        files.append(p)
    return sorted(set(files))


def subject(sel):
    """the last compound selector (the element the rule styles), combinators inside () kept"""
    depth, start = 0, 0
    for i, ch in enumerate(sel):
        depth += (ch in '([') - (ch in ')]')
        if depth == 0 and ch in ' >+~':
            start = i + 1
    return sel[start:].strip()


def subject_names(sel):
    """the element names, ids and classes of the subject, also those in :is() and :where(), not
    those in :not() and attribute selectors"""
    s = re.sub(r'\[[^\]]*\]', '', subject(sel))
    s = re.sub(r':not\((?:[^()]|\([^()]*\))*\)', '', s)
    return {m.group(1) for m in re.finditer(r'(?:(?=[#.])|(?<![:\w-]))([#.]?[a-zA-Z][\w-]*)', s)}


def specificity(sel):
    """(ids, classes, types) of a selector; :where() counts 0, :is() and :not() their highest"""
    best = (0, 0, 0)
    for part in split_list(sel):
        ids = cls = typ = 0
        rest, i = '', 0
        while i < len(part):
            m = re.match(r':(where|is|not|has|matches|-moz-any)\(', part[i:])
            if m:
                depth, j = 1, i + len(m.group(0))
                while j < len(part) and depth:
                    depth += (part[j] == '(') - (part[j] == ')')
                    j += 1
                if m.group(1) != 'where':
                    inner = specificity(part[i + len(m.group(0)):j - 1])
                    ids, cls, typ = ids + inner[0], cls + inner[1], typ + inner[2]
                rest += ' '
                i = j
            else:
                rest += part[i]
                i += 1
        rest = re.sub(r'\[[^\]]*\]', lambda m: (' .a '), rest)
        rest = re.sub(r'::?[\w-]+(\([^()]*\))?', lambda m: ' T ' if m.group(0).startswith('::') else ' .a ', rest)
        ids += len(re.findall(r'#[\w-]+', rest))
        cls += len(re.findall(r'\.[\w-]+', rest))
        typ += len(re.findall(r'(?<![#.\w-])[a-zA-Z][\w-]*', rest))
        best = max(best, (ids, cls, typ))
    return best


def part_of(prop, whole):
    """prop is a longhand of the shorthand whole (margin-inline of margin)"""
    return (prop.startswith(whole + '-') and not whole.startswith('--') and whole not in ('fill', 'stroke')
            and not (whole == 'border' and re.search(r'radius|spacing|collapse|image', prop)))


def same(a, b):
    """two subjects may be the same element: a name in common, or one of them has no element name"""
    typed = lambda n: any(x[0] not in '#.' for x in n)
    return bool(a & b) or not typed(a) or not typed(b)


def keep(old, new, f, root):
    """[(conditions, selector, property, old value, new value)]"""
    (ro, do), (rn, dn) = rows(os.path.join(old, f)), rows(os.path.join(new, f))
    to, tn = tokens(old), tokens(new)
    out = []
    for key, vn in rn.items():
        conds, sel, prop = key
        vo = ro.get(key)
        if vo is None or vo == vn:
            continue
        if any(NOVA in c for c in conds) or re.search(r'::part\(|:host\b|::slotted\(', sel):
            continue
        if not TOKEN.search(vn) or TOKEN.search(vo):
            # colors: a fixed color that became a variable whose color is another one
            # (not for a subject that is only an element name: other style sheets set the color
            # of those elements with more precise rules, which the old color would beat)
            if (COLOR_PROP.search(prop) and not prop.startswith('--') and 'var(' not in vo and 'var(' in vn
                    and any(n[0] in '#.' for n in subject_names(sel))):
                vo = vo.replace('!important', '').strip()
                if norm(vo) != norm(resolve(vn.replace('!important', ''), {**dn, **tn})):
                    out.append((conds, sel, prop, vo, vn))
            continue
        vo = vo.replace('!important', '').strip()
        go, gn = tree_defs(old), tree_defs(new)
        for _ in range(4):  # variables the new style sheet (or, for another sheet's, no theme) defines
            vo = re.sub(r'var\((--[\w-]+)\)', lambda m: do[m.group(1)]
                        if m.group(1) in do and m.group(1) not in dn and m.group(1) not in tn
                        else go[m.group(1)] if m.group(1) not in do and m.group(1) in go and m.group(1) not in gn
                        else m.group(0), vo)
        a, b = size(vo, {**do, **to}, root), size(vn, {**dn, **tn}, root)
        if a == b or numbers(a) == numbers(b) or re.fullmatch(r'var\(--[\w-]+\)', a):  # (a variable: unknown)
            continue
        if 'border-radius-circle' in vn and re.fullmatch(r'(50|100)%|\d{3,}px', vo):
            continue
        out.append((conds, sel, prop, vo, vn))
    # other rules of the new style sheet that set the property on the same element with a more
    # precise selector and keep their value: the old value is !important and would win over them
    kept = {(c, s, p) for c, s, p, _, _ in out}
    res = []
    for conds, sel, prop, vo, vn in out:
        names = subject_names(sel)
        other = sorted({k[1] for k in rn if k[2] == prop and k[1] and k[1] != sel and k not in kept
                        and NOVA not in ' '.join(k[0]) and set(k[0]) <= set(conds)
                        and same(names, subject_names(k[1]))
                        and specificity(k[1]) > specificity(sel)
                        and '::' not in k[1]})  # a pseudo-element in :not() drops the whole rule
        if other and '::' not in sel:
            sel = sel + ':not(' + ', '.join(other) + ')'
        res.append((conds, sel, prop, vo, vn))
    parts = []
    for conds, sel, prop, _, _ in out:
        names = subject_names(sel)
        for k, v in rn.items():
            if (part_of(k[2], prop) and k[1] and k not in kept and NOVA not in ' '.join(k[0])
                    and '::' not in k[1] and any(n[0] in '#.' for n in names & subject_names(k[1]))
                    and specificity(k[1]) > specificity(sel)):
                # not where a still more precise rule has its old value above
                over = sorted({o[1] for o in out if o[2] == k[2] and '::' not in o[1]
                               and same(subject_names(o[1]), subject_names(k[1]))
                               and specificity(o[1]) > specificity(k[1])})
                row = (k[0], k[1] + (':not(' + ', '.join(over) + ')' if over else ''), k[2],
                       v.replace('!important', '').strip(), v)
                if row not in parts:
                    parts.append(row)
    return res + parts


def where(sel, scope):
    """:where(sel): no specificity, so the options of the fork (later, also !important) win; in a
    shadow tree the element is the sibling of the style sheet's <link> or inside one"""
    m = PSEUDO_END.search(sel)
    base, pseudo = (sel[:m.start()], m.group(0)) if m else (sel, '')
    if scope:
        base = f'{scope} {base}, {scope} * {base}'
    return f':where({base}){pseudo}'


def emit(groups):
    """{(doc, f, conds, scope): {sel: [(prop, old, new)]}} -> lines"""
    out, cur = [], None
    for (doc, f, conds, scope), sels in groups.items():
        if doc != cur:
            if cur:
                out.append('}')
            if doc:
                out.append(f'@-moz-document {doc} {{')
            cur = doc
        ind = '  ' if doc else ''
        out.append(f'{ind}/* {f} */')
        pre = ind
        for c in conds:
            out.append(f'{pre}{c} {{'); pre += '  '
        for sel, decls in sels.items():
            sel = ', '.join(where(x, scope) for x in split_list(sel))
            out.append(f'{pre}{sel} {{')
            for prop, vo, vn in decls:
                out.append(f'{pre}  {prop}: {vo} !important; /* {vn} */')
            out.append(f'{pre}}}')
        for c in conds:
            pre = pre[:-2]; out.append(f'{pre}}}')
    if cur:
        out.append('}')
    return out


def main():
    a = sys.argv[1:]
    write = '--write' in a
    a = [x for x in a if x != '--write']
    if len(a) != 2:
        sys.exit('usage: python3 -I tools/pxkeep.py <old Firefox tree> <new Firefox tree> [--write]')
    old, new = a
    groups = {'chrome': {}, 'content': {}}
    unplaced = []
    for f in changed(old, new):
        p = place(f)
        if p is None:
            if keep(old, new, f, 15):
                unplaced.append(f)
            continue
        for target, doc, root, shadow in (p if isinstance(p, list) else [p]):
            scope = WRAP.format(os.path.basename(f)) if shadow else ''
            for conds, sel, prop, vo, vn in keep(old, new, f, root):
                groups[target].setdefault((doc, f, conds, scope), {}).setdefault(sel, []).append((prop, vo, vn))
    for f in unplaced:
        print(f'not placed: {f}', file=sys.stderr)
    for target, g in groups.items():
        lines = emit(g)
        if not write:
            print(f'/* ===== {target} */'); print('\n'.join(lines)); continue
        path = OUT[target]
        s = open(path, encoding='utf-8', newline='').read().replace('\r\n', '\n')
        begin, end = '/* pxkeep.py: begin */\n', '/* pxkeep.py: end */\n'
        if begin not in s:
            s = s.rstrip('\n') + '\n\n' + begin + end
        i, j = s.index(begin) + len(begin), s.index(end)
        s = s[:i] + ''.join(l + '\n' for l in lines) + s[j:]
        open(path, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n'))
        print(f'{path}: {sum(len(d) for sels in g.values() for d in sels.values())} declarations')


if __name__ == '__main__':
    main()
