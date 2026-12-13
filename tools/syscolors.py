# usage: python3 -I tools/syscolors.py <Firefox source tree> [--write]
#
# With Nova Firefox draws some system colors (ButtonBorder, ThreeDShadow, ...) with other colors
# than Firefox 156, in the browser window and other chrome documents and, differently, in pages
# and the dialogs of the settings. A user style sheet cannot redefine a system color, so this
# tool writes again every declaration of Firefox's style sheets that uses one of them, with the
# keyword replaced by the Firefox 156 color for the color scheme where it changed (light-dark()
# keeps the keyword where it did not). The values were measured in Firefox 156.0.1 and 162.0
# (computed color of each keyword, light and dark, in the browser window and in about:preferences).
#
# Left out: declarations in @media (forced-colors) or (prefers-contrast) (the system colors are the
# point there), in the Nova switch (nova_classic.py), and style sheets of macOS and Linux.
# Rules whose element is named only by its element name (tree, splitter) are not written: other
# style sheets set those elements with rules the !important value would beat. They are listed on
# standard error, with the variables that hold such a color, to be looked at by hand: the hand
# rules before the markers cover the ones that show. Other rules of the same style sheet that set
# the property with a more precise selector are left out with :not(), as pxkeep.py does.
#
# Chrome documents get the rules in nova_classic_appearance_extra.css (no @-moz-document: every
# chrome document); pages and the dialogs of the settings get them in
# nova_classic_appearance_content_extra.css, for the style sheets those documents load (toolkit
# global style sheets and widgets, the settings). Both between "/* syscolors.py: begin */" and
# "/* syscolors.py: end */". Without --write the rules go to standard output.
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nova_classic import NOVA, PAGE, ROOTS  # noqa: E402
from pxkeep import rows, emit, specificity, subject_names, same, SKIP, PLACES  # noqa: E402

OLD = '#8f8f9d'  # the color of every changed keyword in Firefox 156
# keyword -> replacement, in chrome documents and in pages
CHROME = {
    'buttonborder': OLD,
    'activeborder': f'light-dark({OLD}, ActiveBorder)',
    'inactiveborder': f'light-dark({OLD}, InactiveBorder)',
    'threedlightshadow': f'light-dark(ThreeDLightShadow, {OLD})',
    'threedshadow': f'light-dark(ThreeDShadow, {OLD})',
    'threedhighlight': f'light-dark(ThreeDHighlight, {OLD})',
}
CONTENT = {
    'buttonborder': OLD,
    'activeborder': f'light-dark({OLD}, ActiveBorder)',
    'inactiveborder': f'light-dark({OLD}, InactiveBorder)',
    'windowframe': f'light-dark({OLD}, WindowFrame)',
    'threedlightshadow': OLD,
    'threedshadow': OLD,
    'threedhighlight': OLD,
    'threeddarkshadow': f'light-dark({OLD}, ThreeDDarkShadow)',
}
WORD = re.compile(r'(?<![-\w])(' + '|'.join(sorted(set(CHROME) | set(CONTENT), key=len, reverse=True)) + r')(?![-\w])', re.I)
CONTENT_DOC = 'url-prefix("about:"), regexp("chrome://(browser/content/(preferences/|search/addEngine)|mozapps/content/(preferences|update)/|formautofill/content/|pippki/content/|global/content/(appPicker|resetProfile)).*"), url("chrome://browser/content/sanitize_v2.xhtml")'
OUT = {'chrome': 'current/css/generalui/nova_classic_appearance_extra.css',
       'content': 'current/css/generalui/nova_classic_appearance_content_extra.css'}
INCONTENT = 'toolkit/themes/shared/in-content/common-shared.css'
SKIP_COND = re.compile(r'forced-colors|prefers-contrast|(?<!not )\(-moz-platform: (macos|linux)\)|' + re.escape(NOVA))


def files(tree):
    out = []
    for r in ROOTS + ['toolkit/content/widgets', 'toolkit/mozapps', 'browser/components']:
        for dp, dn, fn in os.walk(os.path.join(tree, r)):
            for n in fn:
                p = os.path.relpath(os.path.join(dp, n), tree).replace(os.sep, '/')
                if n.endswith('.css') and not SKIP.search('/' + p):
                    out.append(p)
    return sorted(set(out))


def targets(f):
    """[(target, @-moz-document condition)] the style sheet reaches"""
    for pat, p in PLACES:
        if re.search(pat, f):
            return [(t, d) for t, d, _, shadow in (p if isinstance(p, list) else [p]) if not shadow]
    if f.startswith('toolkit/themes/') and not PAGE.search(f) and '/mobile/' not in f:  # global style sheets: chrome documents, pages and dialogs
        return [('chrome', None), ('content', CONTENT_DOC)]
    if f.startswith('browser/themes/') and not PAGE.search(f):
        return [('chrome', None)]
    return []


def main():
    a = sys.argv[1:]
    write = '--write' in a
    a = [x for x in a if x != '--write']
    if len(a) != 1:
        sys.exit('usage: python3 -I tools/syscolors.py <Firefox source tree> [--write]')
    tree = a[0]
    groups = {'chrome': {}, 'content': {}}
    # pages and the dialogs of the settings also load the in-content style sheet, whose rules for
    # the same elements (treecol, .tree-columnpicker-button: border: none and a border-image) take
    # the place of the global ones there: those declarations are left out of the pages
    inc, _ = rows(os.path.join(tree, INCONTENT))
    inc = [(subject_names(k[1]), k[2].split('-')[0]) for k in inc
           if k[1] and NOVA not in ' '.join(k[0]) and not SKIP_COND.search(' '.join(k[0]))]
    for f in files(tree):
        ts = targets(f)
        if not ts:
            continue
        r, _ = rows(os.path.join(tree, f))
        for (conds, sel, prop), val in r.items():
            if not sel or not WORD.search(val) or SKIP_COND.search(' '.join(conds)):
                continue
            if prop.startswith('--'):
                print(f'variable: {f} | {sel} | {prop}: {val}', file=sys.stderr)
                continue
            if re.search(r'::part\(|:host\b|::slotted\(', sel):
                continue
            names = subject_names(sel)
            if not any(n[0] in '#.' for n in names):
                # only an element name: other style sheets set the color of those elements with
                # rules this one would beat (!important); listed for a look by hand
                print(f'element only: {f} | {sel} | {prop}: {val}', file=sys.stderr)
                continue
            other = sorted({k[1] for k in r if k[2] == prop and k[1] and k[1] != sel
                            and NOVA not in ' '.join(k[0]) and set(k[0]) <= set(conds)
                            and same(names, subject_names(k[1]))
                            and specificity(k[1]) > specificity(sel) and '::' not in k[1]})
            s = sel + ':not(' + ', '.join(other) + ')' if other and '::' not in sel else sel
            v = val.replace('!important', '').strip()
            for target, doc in ts:
                if target == 'content' and '.tree-columnpicker-button' in names:
                    continue  # written by hand in nova_classic_appearance_content_extra.css (not on every page, not with the focus)
                if target == 'content' and f != INCONTENT and any(
                        fam == prop.split('-')[0] and names & n for n, fam in inc):
                    continue
                m = CHROME if target == 'chrome' else CONTENT
                nv = WORD.sub(lambda x: m.get(x.group(1).lower(), x.group(1)), v)
                if nv != v:
                    groups[target].setdefault((doc, f, conds, ''), {}).setdefault(s, []).append((prop, nv, v))
    for target, g in groups.items():
        lines = emit(g)
        if not write:
            print(f'/* ===== {target} */'); print('\n'.join(lines)); continue
        path = OUT[target]
        s = open(path, encoding='utf-8', newline='').read().replace('\r\n', '\n')
        begin, end = '/* syscolors.py: begin */\n', '/* syscolors.py: end */\n'
        if begin not in s:
            s = s.rstrip('\n') + '\n\n' + begin + end
        i, j = s.index(begin) + len(begin), s.index(end)
        s = s[:i] + ''.join(l + '\n' for l in lines) + s[j:]
        open(path, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n'))
        print(f'{path}: {sum(len(d) for sels in g.values() for d in sels.values())} declarations')


if __name__ == '__main__':
    main()
