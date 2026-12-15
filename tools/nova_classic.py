# usage: python3 -I tools/nova_classic.py <Firefox source tree> <chrome|content> <output .css> [--report <file>]
#
# chrome: for userChrome.css (browser window, design tokens of tokens-platform.css)
# content: for userContent.css (about: pages, design tokens of tokens-brand.css)
#
# Writes a CSS file that, while browser.nova.enabled is true, gives back the values Firefox
# uses when it is false. The tree is the Firefox source of one release (tools/fetch-trees.sh,
# <work dir>/trees/<version>).
#
# Firefox switches its look in two ways:
#   - a declaration inside @media -moz-pref("browser.nova.enabled") overrides the
#     declaration of the same property for the same selector outside it (or inside
#     @media not -moz-pref("browser.nova.enabled"));
#   - a whole file is imported only with or only without the pref (view-nova.css and
#     view-proton.css).
# For every property that Firefox sets for a selector while the pref is on, this tool
# writes the declarations Firefox has for that property and selector while the pref is
# off, in Firefox's cascade order (@layer order, then source order), with their other
# @media / @supports conditions, as !important. A property that has no value for that
# selector while the pref is off cannot be given back this way; it is listed in the
# report, to be handled by hand. Declarations for ::part() selectors are not written (user
# style sheets ignore them); they are listed in the report too.
import glob, os, re, sys

NOVA = '-moz-pref("browser.nova.enabled")'
# files with a Nova switch that style the browser window and the pages CustomCSSforFx styles
ROOTS = ['browser/themes', 'browser/components/sidebar', 'browser/components/contextualidentity',
         'browser/components/firefoxview', 'browser/components/extensions', 'toolkit/themes',
         'toolkit/content/widgets', 'toolkit/mozapps/extensions', 'browser/themes/shared/preferences']
# style sheets of components of the browser window itself (user style sheets reach their shadow
# trees too): the sidebar launcher, the drag-to-pin promo in the vertical tab strip and the open
# tabs preview panel. The other components' style sheets (the sidebar pages, panels in their own
# shadow trees) use selectors such as body, .card or #container: written for the whole window
# they would reach other elements.
WINDOW_SIDEBAR = r'sidebar/sidebar-(main|pins-promo|opentabs-preview)\.css$'
WINDOW_COMPONENTS = re.compile(r'^browser/components/(contextualidentity/content/(usercontext|container-select)\.css$|'
                               + WINDOW_SIDEBAR + ')')
# the sidebar pages (chrome://browser/content/sidebar/sidebar-*.html) and their components
SIDEBAR = re.compile(r'^browser/components/(?!' + WINDOW_SIDEBAR + ')sidebar/')
SKIP = re.compile(r'/(osx|linux)/')
# style sheets whose general names (.text-link, .close-button) are meant for a page or a component
# of the sidebar only: not used for the other names of the window's elements
OTHER_PAGES = re.compile(r'^browser/(themes/shared/syncedtabs|components/sidebar)/')
# imported as a whole only with (True) or without (False) the pref
WHOLE = {'browser/themes/shared/urlbar/view-nova.css': True,
         'browser/themes/shared/urlbar/view-proton.css': False}


# ---------------------------------------------------------------- parsing
def strip(text):
    out, i, n = [], 0, len(text)
    while i < n:
        c = text[i]
        if text.startswith('/*', i):
            j = text.find('*/', i + 2)
            i = n if j < 0 else j + 2
            out.append(' ')
        elif c in '"\'':
            j = i + 1
            while j < n and text[j] != c:
                j += 2 if text[j] == '\\' else 1
            out.append(text[i:j + 1])
            i = j + 1
        else:
            out.append(c)
            i += 1
    lines = [l for l in ''.join(out).split('\n') if not l.lstrip().startswith('%')]
    return '\n'.join(lines)


def parse(t, i=0):
    """-> (items, i). item: ('decl', prop, value) | ('block', prelude, items) | ('stmt', text)"""
    items, buf, n = [], [], len(t)
    depth = 0
    while i < n:
        c = t[i]
        if c in '"\'':
            j = i + 1
            while j < n and t[j] != c:
                j += 2 if t[j] == '\\' else 1
            buf.append(t[i:j + 1]); i = j + 1; continue
        if c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
        if depth == 0 and c == '{':
            pre = ''.join(buf).strip(); buf = []
            kids, i = parse(t, i + 1)
            items.append(('block', pre, kids)); continue
        if depth == 0 and c == '}':
            s = ''.join(buf).strip()
            if s:
                items.append(decl_or_stmt(s))
            return items, i + 1
        if depth == 0 and c == ';':
            s = ''.join(buf).strip(); buf = []
            if s:
                items.append(decl_or_stmt(s))
            i += 1; continue
        buf.append(c); i += 1
    s = ''.join(buf).strip()
    if s:
        items.append(decl_or_stmt(s))
    return items, i


def decl_or_stmt(s):
    if s.startswith('@'):
        return ('stmt', s)
    m = re.match(r'([-\w]+)\s*:(.*)$', s, re.S)
    if not m:
        return ('stmt', s)
    return ('decl', m.group(1).strip(), ' '.join(m.group(2).split()))


def split_list(sel):
    out, depth, buf = [], 0, []
    for c in sel:
        if c in '([':
            depth += 1
        elif c in ')]':
            depth -= 1
        if c == ',' and depth == 0:
            out.append(''.join(buf).strip()); buf = []
        else:
            buf.append(c)
    out.append(''.join(buf).strip())
    return [s for s in out if s]


def nest(parent, child):
    kids = split_list(' '.join(child.split()))
    if not parent:
        return kids
    p = parent[0] if len(parent) == 1 else ':is(' + ', '.join(parent) + ')'
    # & stands for :is(parent). Written out as text it is the same only where it starts the
    # selector or the parent is one compound selector: ".x > &" with the parent ".a > .b" is
    # ".x > :is(.a > .b)" (the element's parent is both .x and .b), not ".x > .a > .b".
    complex_p = p if p.startswith(':is(') or not re.search(r'[\s>+~]', p) else ':is(' + p + ')'
    out = []
    for k in kids:
        if '&' in k:
            out.append(p + k[1:].replace('&', complex_p) if k.startswith('&') else k.replace('&', complex_p))
        else:
            out.append(p + ' ' + k)
    return out


def nova_of(cond):
    """(nova: True/False/None, rest of the condition or '')"""
    c = ' '.join(cond.split())
    if NOVA not in c:
        return None, c
    m = re.fullmatch(r'(.+?) or ' + re.escape(NOVA) + r'|' + re.escape(NOVA) + r' or (.+)', c)
    if m:  # "<other> or nova": always with the pref, with <other> without it
        return 'or', (m.group(1) or m.group(2)).strip()
    neg = re.search(r'not\s*\(?\s*' + re.escape(NOVA), c)
    rest = re.sub(r'not\s*\(\s*' + re.escape(NOVA) + r'\s*\)', 'not ' + NOVA, c)  # not (nova) -> not nova
    for pat in (r'\(?\s*not\s+' + re.escape(NOVA) + r'\s*\)?', re.escape(NOVA)):
        rest = re.sub(pat, '', rest, count=1)
    rest = re.sub(r'^\s*and\s+|\s+and\s*$', '', rest.strip())
    rest = re.sub(r'\(\s*\)', '', rest).strip()
    if rest.startswith('and '):
        rest = rest[4:]
    return (False if neg else True), rest.strip()


class Decl:
    __slots__ = ('sel', 'prop', 'val', 'conds', 'nova', 'layer', 'order', 'file')


def walk(items, sel, conds, nova, layer, layers, out, f):
    for it in items:
        if it[0] == 'decl':
            if sel is None:
                continue
            d = Decl()
            d.sel, d.prop, d.val, d.conds, d.nova, d.layer, d.file = tuple(sel), it[1], it[2], tuple(conds), nova, layer, f
            d.order = len(out)
            out.append(d)
        elif it[0] == 'stmt':
            m = re.match(r'@layer\s+([^{;]+)$', it[1])
            if m and ',' in m.group(1):
                for name in split_list(m.group(1)):
                    if name not in layers:
                        layers.append(name)
        else:
            pre, kids = it[1], it[2]
            if pre.startswith('@media') or pre.startswith('@supports'):
                kind = 'media' if pre.startswith('@media') else 'supports'
                cond = pre[len('@' + kind):].strip()
                nv, rest = nova_of(cond) if kind == 'media' else (None, cond)
                if nv == 'or':
                    if nova is not False:
                        walk(kids, sel, conds, True, layer, layers, out, f)
                    if nova is not True:
                        walk(kids, sel, conds + [f'@media {rest}'], False, layer, layers, out, f)
                    continue
                if nv is not None and nova is not None and nv != nova:
                    continue  # unreachable
                c2 = conds + ([f'@{kind} {rest}'] if rest else [])
                walk(kids, sel, c2, nova if nv is None else nv, layer, layers, out, f)
            elif pre.startswith('@layer'):
                name = pre[len('@layer'):].strip()
                if name and name not in layers:
                    layers.append(name)
                walk(kids, sel, conds, nova, name or layer, layers, out, f)
            elif pre.startswith('@'):
                continue  # @keyframes, @font-face, @property, @container ...
            else:
                walk(kids, nest(sel, pre), conds, nova, layer, layers, out, f)


DS = 'toolkit/themes/shared/design-system/dist/'
SHARED, PLATFORM, BRAND = DS + 'tokens-shared.css', DS + 'tokens-platform.css', DS + 'tokens-brand.css'
# design tokens of components (moz-page-nav.tokens.css ...)
WIDGET_TOKENS = re.compile(r'^toolkit/content/widgets/.*\.tokens\.css$')
# style sheets of other documents than the browser window (pages and dialogs)
PAGE = re.compile(r'(^|/)(about[^/]*|blockedSite|error-pages|pageInfo|sanitizeDialog[^/]*|commonDialog|alert|'
                  r'appPicker|profile[^/]*|offlineSupportPages|setDesktopBackground|dirListing[^/]*|webRTC-indicator|'
                  r'datetimeinputpickers|organizer|allDownloadsView|editBookmark)\.css$|'
                  r'/(preferences|privatebrowsing|in-content|migration|reader|narrate|pictureinpicture)/')
# style sheets of shadow trees and of dialogs
SHADOW = re.compile(r'(^|/)(arrowscrollbox|menulist|videocontrols|dialog|wizard)\.css$')
# container-editor.css imports usercontext.css first
CONTAINER_EDITOR = ['browser/components/contextualidentity/content/usercontext.css',
                    'browser/themes/shared/usercontext/container-editor.css']
# the PDF viewer: its document has the address of the PDF file, so no @-moz-document condition
# finds it; its rules get the root of viewer.html (<html mozdisallowselectionprint>) instead
PDFJS = 'toolkit/components/pdfjs/content/web/viewer.css'
PDFJS_GUARD = 'root::root[mozdisallowselectionprint]'
# a dialog shown inside the browser window (prompts, permissions, bookmarks, clearing data): SubDialog
# adds in-content/common.css and this attribute; in a window of its own the same document has neither
SUBDIALOG_GUARD = 'root::root[subdialog]'
# the Screenshots overlay of a web page: a shadow tree (anonymous content) whose style sheet
# overlay.css imports in-content/common.css; the design tokens are set on its host
# (:host(.anonymous-content-host)), which a user style sheet cannot reach, so they are given back
# on the overlay's top element instead and its rules are kept under it
SCREENSHOTS = 'browser/components/screenshots/overlay/overlay.css'
SCREENSHOTS_GUARD = 'shadow:#screenshots-component'
PDFJS_BASE = 'resource://pdf.js/web/'
# a url() of a variable resolves against the style sheet of the declaration that uses the
# variable: the viewer's variables with a relative url() are written again with the address in
# full, so that the declarations written back here find their pictures
REL_URL = re.compile(r'''url\(\s*(["']?)(?![a-z][-a-z0-9+.]*:|#|/)([^"')]+)\1\s*\)''')


def absolute_urls(val, base):
    return REL_URL.sub(lambda m: f'url("{base}{m.group(2)}")', val)
OFF_TOKENS = set()  # design tokens Firefox has without Nova (in the browser window or in pages)
DOC = None  # the document generate() works on
TREE = None  # the Firefox source tree


def css_files(tree):
    files = []
    for r in ROOTS:
        for dp, dn, fn in os.walk(os.path.join(tree, r)):
            for n in fn:
                if n.endswith('.css'):
                    p = os.path.relpath(os.path.join(dp, n), tree).replace(os.sep, '/')
                    if not SKIP.search('/' + p):
                        files.append(p)
    return sorted(set(files))


WIDGETS = 'toolkit/content/widgets.css'  # only imports style sheets of toolkit/themes


def load_order(tree, files):
    """files in the order browser.xhtml loads them (its links, then the @import rules of each):
    between rules of the same layer and specificity the later one wins. The style sheets of the
    shadow trees and the ones a script adds come before them: they have no rules for the same
    elements, or the window's own rules win."""
    place = {}
    for f in files + [WIDGETS]:
        place.setdefault(os.path.basename(f), []).append(f)

    def resolve(url):
        """the file of a chrome:// or relative URL: the one whose folders are most like the URL's"""
        if url == 'chrome://browser/skin/':
            url += 'browser.css'
        m = re.match(r'chrome://(browser|global)/(skin|content)/(.*)', url)
        top = {'browser': 'browser/', 'global': 'toolkit/'}[m.group(1)] if m else ''
        parts = (m.group(3) if m else url).split('/')
        found = [f for f in place.get(parts[-1], []) if f.startswith(top)
                 and (not m or ('/themes/' in f) == (m.group(2) == 'skin'))]
        return max(found, key=lambda f: (sum(x in f.split('/') for x in parts[:-1]), -f.count('/')), default=None)

    order = []

    def add(f):
        if f and f not in order and f not in path:
            path.append(f)
            t = strip(open(os.path.join(tree, f), encoding='utf-8', errors='replace').read())
            for m in re.finditer(r'@import\s+(?:url\()?["\']([^"\']+)', t):
                add(resolve(m.group(1)))
            path.pop()
            order.append(f)
    path = []
    page = open(os.path.join(tree, 'browser/base/content/browser.xhtml'), encoding='utf-8').read()
    for m in re.finditer(r'<link\s+rel="stylesheet"\s+href="([^"]+)"', page):
        add(resolve(m.group(1)))
    return [f for f in files if f not in order] + [f for f in order if f in files]


def documents(tree, target):
    """[(@-moz-document condition or None, style sheets in the order the document loads them)]"""
    files = css_files(tree)
    widgets = [p for p in files if WIDGET_TOKENS.search(p)]
    if target == 'chrome':  # browser.xhtml: global.css (tokens-platform.css) and the browser's style sheets
        window = [p for p in files if (p.startswith(('browser/themes/', 'toolkit/themes/')) or WINDOW_COMPONENTS.search(p))
                  and not p.startswith((DS, 'browser/themes/addons/'))  # built-in themes: only when chosen
                  and not PAGE.search(p) and not SHADOW.search(p)]
        return [(None, [SHARED, PLATFORM] + widgets + load_order(tree, window)),
                (SUBDIALOG_GUARD, [SHARED, PLATFORM, SHARED, BRAND] + widgets
                 + [p for p in files if p.startswith('toolkit/themes/shared/in-content/')]),
                ('url-prefix("chrome://browser/content/sidebar/")',
                 [SHARED, PLATFORM] + widgets + [p for p in files if SIDEBAR.search(p)]),
                # sidebar panels that are pages of other parts (passwords, AI chatbot, page assist) and
                # pages the window shows in a dialog (print preview, screenshot, text of a picture,
                # sharing, messages): the common style sheet of the sidebar pages and in-content/common.css
                ('url("chrome://global/content/megalist/megalist.html"), '
                 'url-prefix("chrome://global/content/print.html"), '
                 'url-prefix("chrome://browser/content/screenshots/screenshots-preview.html"), '
                 'url-prefix("chrome://browser/content/textrecognition/textrecognition.html"), '
                 'url-prefix("chrome://browser/content/sharing/contentSharingModal.xhtml"), '
                 'url-prefix("chrome://browser/content/spotlight.html"), '
                 'url("chrome://browser/content/genai/chat.html"), '
                 'url("chrome://browser/content/genai/pageAssist.html")',
                 [SHARED, BRAND] + widgets + [p for p in files if p.startswith('toolkit/themes/shared/in-content/')]
                 + ['browser/components/sidebar/sidebar.css'])]
    # pages: in-content/common.css (tokens-brand.css); about:preferences also global.css first
    incontent = [p for p in files if p.startswith('toolkit/themes/shared/in-content/')]
    brand = [SHARED, BRAND] + widgets + incontent
    under = lambda d: [p for p in files if p.startswith(d)]
    return [('url-prefix("about:")', brand),
            # the dialogs of the settings (chrome://browser/content/preferences/dialogs/*.xhtml and the ones of
            # other parts: primary password, addresses, cards, certificates, update history) are
            # documents of the page's frames, so userChrome.css does not reach them
            ('url-prefix("about:preferences"), url-prefix("about:settings"), '
             'regexp("chrome://(browser/content/(preferences/|search/addEngine|sanitize_v2)|mozapps/content/(preferences|update)/|formautofill/content/|pippki/content/|global/content/(appPicker|resetProfile)).*")',
             [SHARED, PLATFORM] + brand + under('browser/themes/shared/preferences/') + CONTAINER_EDITOR),
            # dialogs the settings open in their frames: clearing data (the rules above and its own style
            # sheet) and importing data (in-content/common.css; the wizard is a shadow tree of the dialog). The settings add
            # preferences.css to every dialog they open.
            ('url("chrome://browser/content/sanitize_v2.xhtml")',
             ['browser/themes/shared/sanitizeDialog_v2.css']),
            ('url("chrome://browser/content/migration/migration-dialog-window.html")',
             brand + under('browser/themes/shared/migration/') + ['browser/themes/shared/preferences/preferences.css']),
            ('url-prefix("about:addons")', brand + ['toolkit/mozapps/extensions/content/aboutaddons.css']),
            ('url-prefix("about:privatebrowsing")', brand + under('browser/themes/shared/privatebrowsing/')),
            ('url-prefix("about:firefoxview")', brand + ['browser/components/firefoxview/firefoxview.css']),
            # the PDF viewer: viewer.css imports tokens-brand.css when pdfjs.enableNova is true
            (PDFJS_GUARD, [SHARED, BRAND, PDFJS]),
            (SCREENSHOTS_GUARD, [SHARED, PLATFORM, SHARED, BRAND] + incontent + [SCREENSHOTS])]


# Address bar results. Without Nova a result row is
#   .urlbarView-row-inner > .urlbarView-no-wrap > (favicon, type-icon, tail-prefix, title, tags,
#   title-separator, action), .urlbarView-url
# and only a rich suggestion ([rich-suggestion]) has .urlbarView-row-body. With Nova every row is
#   .urlbarView-row-inner > favicon, type-icon, .urlbarView-row-body > .urlbarView-row-body-top >
#   (.urlbarView-row-body-top-no-wrap > (tail-prefix ... action), .urlbarView-url)
# and no row has [rich-suggestion]: the rows of rich suggestions are those with [icon-size] (tips,
# Firefox Suggest), of type rich-search (search suggestions with an icon), weather results that are
# not dynamic, and rows with a url under the title (.with-bottom-url). Without Nova every row that
# matches RICH_LIST also has [rich-suggestion]. nova_rows() turns a selector for the rows without
# Nova into one for the same elements with Nova; the rule keeps its selector too, for the rows of
# dynamic results, which build their content (their own .urlbarView-no-wrap) from a template in
# both looks. not_rich() makes a :not([rich-suggestion]) of that kept selector leave out the rich
# rows of Nova too; without Nova it matches the same rows.
RICH_LIST = '[icon-size], [type="rich-search"], [type="weather"]:not([dynamicType]), .with-bottom-url'
RICH_NOVA = ':is(' + RICH_LIST + ')'
NOT_RICH = ':not([rich-suggestion], ' + RICH_LIST + ')'
ROW_TOP = '.urlbarView-row-inner > .urlbarView-row-body > .urlbarView-row-body-top'


def not_rich(sel):
    return sel.replace(':not([rich-suggestion])', NOT_RICH)


# Without Nova the rows of rich suggestions are built like every row with Nova (row body, top line):
# the Nova form of a selector would reach them there. GUARD on the selected element keeps it to the
# other rows; with Nova no row has [rich-suggestion], so it changes nothing (and :where() adds no
# specificity).
GUARD = ':where(:not([rich-suggestion], [rich-suggestion] *))'
# a rule that, without Nova, reaches only rows that are not rich suggestions (it names no
# [rich-suggestion]): with Nova it must leave out the rich rows too
GUARD_PLAIN_ROWS = ':where(:not([rich-suggestion], [rich-suggestion] *, .urlbarView-row' + RICH_NOVA + ' *))'
GUARD_MARK = ':where(:not([rich-suggestion], [rich-suggestion] *'


def strip_guard(sel):
    return sel.replace(GUARD_PLAIN_ROWS, '').replace(GUARD, '')


def names_rich(sel):
    """the selector picks rich rows ([rich-suggestion] other than in :not())"""
    return '[rich-suggestion]' in sel.replace(NOT_RICH, '').replace(':not([rich-suggestion])', '')
PSEUDO_END = re.compile(r'((::|:(?=(before|after|first-line|first-letter|marker|placeholder)\b))[\w-]+(\([^()]*\))?)+$')


def guarded(sel, guard):
    m = PSEUDO_END.search(sel)
    i = m.start() if m else len(sel)
    return sel[:i] + guard + sel[i:]


def nova_rows(sel, guard=True, plain_rows=False):
    """plain_rows: the guard of a selector that names no [rich-suggestion] also leaves out the rich
    rows of Nova"""
    if GUARD_MARK in sel:  # already the Nova form
        return sel
    sel = sel.replace(NOT_RICH, ':not([rich-suggestion])')
    if 'dynamicType' in sel or 'urlbarView-dynamic' in sel:
        return sel
    s = nova_rows_plain(sel)
    if not guard or s == sel:
        return s
    return guarded(s, GUARD_PLAIN_ROWS if plain_rows and not names_rich(sel) else GUARD)


def nova_rows_plain(sel):
    s = sel.replace('[rich-suggestion]', RICH_NOVA)
    # favicon and badge: children of the row
    s = re.sub(r'(\.urlbarView-row-inner\s*>\s*)?\.urlbarView-no-wrap(\s*>\s*|\s+)(?=(:is\()?\.urlbarView-(favicon|type-icon)\b)',
               lambda m: '.urlbarView-row-inner' + (' > ' if '>' in m.group(2) else ' '), s)
    # the other parts: in the top line of the row body
    s = re.sub(r'\.urlbarView-row-inner\s*>\s*\.urlbarView-no-wrap\b', ROW_TOP + ' > .urlbarView-row-body-top-no-wrap', s)
    s = re.sub(r'\.urlbarView-no-wrap\b', '.urlbarView-row-body-top-no-wrap', s)
    s = re.sub(r'\.urlbarView-row-inner\s*>\s*(?=(:is\()?\.urlbarView-(url|explanation)\b)', ROW_TOP + ' > ', s)
    return s


# built-in elements whose shadow tree uses the tokens of a component (menulist.css)
BUILT_IN = {'moz-select': ['menulist']}
_SUBCLASSES = {}


def element_tags(tag):
    """The element of a component and the custom elements whose classes extend its class
    (container-select: class ContainerSelect extends MozSelect), as a selector list."""
    if tag not in _SUBCLASSES:
        base = ''.join(w.capitalize() for w in tag.split('-'))
        tags = [tag] + BUILT_IN.get(tag, [])
        for f in sorted(glob.glob(os.path.join(TREE, '**', '*.mjs'), recursive=True)):
            try:
                text = open(f, encoding='utf-8').read()
            except (OSError, UnicodeDecodeError):
                continue
            for cls in re.findall(r'class\s+(\w+)\s+extends\s+' + base + r'\b', text):
                tags += re.findall(r'customElements\.define\(\s*["\']([-a-z]+)["\'],\s*' + cls + r'\b', text)
        _SUBCLASSES[tag] = tags
    return _SUBCLASSES[tag]


def load(tree, files):
    decls, layers, used = [], [], []
    for p in files:
        t = open(os.path.join(tree, p), encoding='utf-8', errors='replace').read()
        if NOVA in t or p in WHOLE:
            used.append(p)
        items, _ = parse(strip(t))
        n = len(decls)
        walk(items, None, [], WHOLE.get(p), None, layers, decls, p)
        if WHOLE.get(p) is False:  # the rules for the rows without Nova, for the rows with Nova
            for d in decls[n:]:
                d.sel = tuple(dict.fromkeys(y for x in d.sel for y in (not_rich(x), nova_rows(x, plain_rows=True))))
    return decls, layers, used


def off_tokens(tree):
    decls, _, _ = load(tree, [SHARED, PLATFORM, BRAND])
    return {d.prop for d in decls if d.nova is not True and d.prop.startswith('--')}


# ---------------------------------------------------------------- selectors
def split_top(sel, seps):
    """split at the characters of seps outside () and [] -> list of (part, separator)"""
    out, depth, buf = [], 0, []
    for c in sel:
        if c in '([':
            depth += 1
        elif c in ')]':
            depth -= 1
        if depth == 0 and c in seps:
            out.append(''.join(buf)); buf = []
        else:
            buf.append(c)
    out.append(''.join(buf))
    return out


def specificity(sel):
    """(ids, classes, types) of one complex selector"""
    a = b = c = 0
    i, n = 0, len(sel)
    while i < n:
        ch = sel[i]
        if ch == '#':
            a += 1; i += 1
            while i < n and re.match(r'[-\w]', sel[i]): i += 1
        elif ch == '.':
            b += 1; i += 1
            while i < n and re.match(r'[-\w]', sel[i]): i += 1
        elif ch == '[':
            b += 1; j = i; d = 0
            while j < n:
                if sel[j] == '[': d += 1
                elif sel[j] == ']':
                    d -= 1
                    if d == 0: break
                j += 1
            i = j + 1
        elif ch == ':':
            pe = sel.startswith('::', i)
            j = i + (2 if pe else 1)
            m = re.match(r'[-\w]+', sel[j:])
            name = m.group(0) if m else ''
            j += len(name)
            arg = None
            if j < n and sel[j] == '(':
                d, k = 0, j
                while k < n:
                    if sel[k] == '(': d += 1
                    elif sel[k] == ')':
                        d -= 1
                        if d == 0: break
                    k += 1
                arg = sel[j + 1:k]; j = k + 1
            if pe or name in ('before', 'after', 'first-line', 'first-letter'):
                c += 1
            elif name == 'where':
                pass
            elif name in ('is', 'not', 'has', 'matches', '-moz-any') and arg is not None:
                best = max((specificity(x.strip()) for x in split_list(arg)), default=(0, 0, 0))
                a, b, c = a + best[0], b + best[1], c + best[2]
            else:
                b += 1
            i = j
        elif re.match(r'[a-zA-Z_]', ch) or ch == '*':
            j = i
            while j < n and re.match(r'[-\w|*]', sel[j]): j += 1
            if ch != '*':
                c += 1
            i = j
        else:
            i += 1
    return (a, b, c)


def zero(sel):
    """the selector with specificity 0, so that the order of the rules decides"""
    # first pseudo-element (::x) outside brackets: it cannot be inside :where()
    depth, k = 0, -1
    for i, ch in enumerate(sel):
        if ch in '([': depth += 1
        elif ch in ')]': depth -= 1
        elif depth == 0 and sel.startswith('::', i):
            k = i; break
    if k == 0:
        return sel
    if k > 0:
        return ':where(' + sel[:k].strip() + ')' + sel[k:]
    return ':where(' + sel + ')'


def subject_tags(sel):
    """the tag names of the element the rule styles (:is(menu, menuitem): both)"""
    return sorted(x for x in subjects(sel) if x[0] not in '#.:*')


def last_compound(sel):
    """the last compound selector, with the parentheses inside it"""
    depth, i = 0, len(sel)
    for j in range(len(sel) - 1, -1, -1):
        c = sel[j]
        if c in ')]':
            depth += 1
        elif c in '([':
            depth -= 1
        elif depth == 0 and c in ' >+~':
            break
        i = j
    return sel[i:]


def closing(s, i):
    """index of the parenthesis that closes the one at i"""
    depth = 0
    for j in range(i, len(s)):
        depth += {'(': 1, ')': -1}.get(s[j], 0)
        if depth == 0:
            return j
    return -1


def subjects(sel):
    """ids, classes and tag names of the last compound (the element the rule styles). A compound
    made of :is() or :where() (nesting writes & as :is(parent)) has the subjects of its arguments."""
    sel = strip_guard(sel).strip()
    last = last_compound(sel)
    # the parts of the compound outside parentheses and brackets
    top, depth, groups, k = [], 0, [], 0
    while k < len(last):
        c = last[k]
        if c == '(' and depth == 0:
            e = closing(last, k)
            name = re.search(r':([-\w]+)$', last[:k])
            if name and name.group(1) in ('is', 'where') and e > 0:
                groups.append(last[k + 1:e])
            k = e + 1 if e > 0 else len(last)
            continue
        if c == '[':
            depth += 1
        elif c == ']':
            depth -= 1
        elif depth == 0:
            top.append(c)
        k += 1
    plain = re.sub(r'::?[-\w]+', '', ''.join(top).split('::')[0])
    if groups and not re.search(r'[#.][-\w]|^[a-zA-Z]', re.sub(r'^[-\w*]*\|', '', plain)) \
            and not re.search(r':(root|host)\b', ''.join(top)):
        # a compound of :is() / :where() only (nesting writes & as :is(parent)): the subjects of
        # the first group that has some
        for g in groups:
            keys = set()
            for arg in split_list(g):
                keys |= subjects(arg)
            if keys - {'*'}:
                return keys
    flat = sel
    while True:  # drop the arguments of :is(), :not() ... and attribute selectors
        f2 = re.sub(r'\([^()]*\)|\[[^\[\]]*\]', '', flat)
        if f2 == flat:
            break
        flat = f2
    last = re.split(r'\s*[\s>+~]\s*', flat)[-1]
    last = re.sub(r'^[-\w*]*\|', '', last.split('::')[0])  # xul|findbar: findbar
    keys = set(re.findall(r'[#.][-\w]+', last))
    m = re.match(r'[a-zA-Z][-\w]*', last)
    if m and not keys:  # a tag name only when there is no id or class
        keys.add(m.group(0))
    if not keys:
        keys = set(re.findall(r':[-\w]+', last)) or {'*'}
    return keys


# ---------------------------------------------------------------- generation
def norm_sel(sel):
    """Selector list without the :host parts (user style sheets do not match them)."""
    s = [x for x in sel if not x.startswith(':host')]
    return ', '.join(s)


def shorthands(prop):
    """the shorthand properties that set prop (border-bottom-style: border-bottom, border-style, border)"""
    out = []
    m = re.fullmatch(r'border-(top|right|bottom|left|block|inline|block-start|block-end|inline-start|inline-end)-(style|width|color)', prop)
    if m:
        out += ['border-' + m.group(1), 'border-' + m.group(2), 'border']
        if '-' in m.group(1):
            out.insert(1, 'border-' + m.group(1).split('-')[0])
    m = re.fullmatch(r'border-(top|right|bottom|left|block|inline|block-start|block-end|inline-start|inline-end|style|width|color)', prop)
    if m:
        out += ['border']
    m = re.fullmatch(r'(padding|margin|inset)-(top|right|bottom|left|block|inline|block-start|block-end|inline-start|inline-end)', prop)
    if m:
        if '-' in m.group(2):
            out.append(m.group(1) + '-' + m.group(2).split('-')[0])
        out.append(m.group(1))
    m = re.fullmatch(r'(outline|background|font|flex|grid|list-style|text-decoration)-[-a-z]+', prop)
    if m:
        out.append(m.group(1))
    if prop.startswith('border-') and prop.endswith('-radius'):
        out.append('border-radius')
    return tuple(out)


UNSET = re.compile(r'(border|outline|box-shadow|background|margin|padding|opacity|will-change|transition|'
                   r'transform|translate|scale|rotate|filter|backdrop-filter|clip-path|mask|gap|row-gap|'
                   r'column-gap|width|height|inset|text-decoration|text-shadow|order)(-[-a-z]+)?')


def plain_compound(sel):
    """the ids and classes of the element a selector styles, when they are two or more and the
    last compound has no :is() / :where() / :not() (.close-icon.findbar-closebutton), else None"""
    lc = re.sub(r'::.*$', '', last_compound(strip_guard(sel)))
    if '(' in lc:
        return None
    ks = re.findall(r'[#.][-\w]+', lc)
    return ''.join(ks) if len(ks) > 1 else None


def restrict(sel, comp):
    """sel for the elements of the compound comp only"""
    i = sel.find('::')
    return (sel + f':where({comp})') if i < 0 else sel[:i] + f':where({comp})' + sel[i:]


def elements():
    """the elements of the browser window (tools/window-elements.txt, a tree by indentation), each
    as the set of its names ({'tag:hbox', '#select-translations-panel-header-row',
    '.panel-header'}) and of the names of its ancestors and itself; and for every name the numbers
    of its elements"""
    sets, around, by, path = [], [], {}, []
    for line in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'window-elements.txt'), encoding='utf-8'):
        tag, *names = line.split()
        own = {'tag:' + tag, *names}
        depth = len(line) - len(line.lstrip(' '))
        path[depth:] = [(path[depth - 1] if depth else set()) | own]
        sets.append(own)
        around.append(path[depth])
        for n in own:
            by.setdefault(n, set()).add(len(sets) - 1)
    return sets, around, by


def reached(sel, window, cache={}):
    """the numbers of the elements of the window that sel can style, by their names and the names
    of their ancestors (states and attributes left aside)"""
    if sel not in cache:
        sets, around, by = window
        ks = {k if strong(k) else 'tag:' + k for k in subjects(sel)} - {'tag:*'}
        found = [by.get(k, set()) for k in ks]
        ns = set()
        if found and not any(k[0] == ':' for k in ks):
            # .a.b: an element with all the names; :is(.a, .b): with one of them
            ns = set().union(*found) if '(' in last_compound(sel) else set.intersection(*found)
        flat = strip_guard(sel)
        while True:  # the names outside parentheses and attribute selectors
            f2 = re.sub(r'\([^()]*\)|\[[^\[\]]*\]', '', flat)
            if f2 == flat:
                break
            flat = f2
        need = set(re.findall(r'[#.][-\w]+', flat)) - {'#main-window'}
        cache[sel] = {n for n in ns if need <= around[n]}
    return cache[sel]


def strong(key):
    """an id, class or pseudo-class (:root) names the element; a tag name does not"""
    return key[0] in '#.:'


def family(f):
    """the document whose rules compete (generate() works on one document at a time)"""
    return DOC


def generate(decls, layers):
    """The declarations to write, one per complex selector, in the order of Firefox's cascade
    without Nova (layers, then specificity, then source order); written with specificity 0,
    the order of the rules gives the same winner."""
    lrank = {n: i for i, n in enumerate(layers)}

    def rank(d):  # cascade order of author normal declarations: layers first, unlayered last
        return (lrank.get(d.layer, -1) if d.layer else len(layers) + 1, d.order)

    touched = {d.prop for d in decls if d.nova is not None}
    # in a shadow tree the tokens are set on its host, where a token that refers to another
    # one (--button-border: ... var(--button-border-color)) gets its value; the elements under
    # it inherit that value. Written back on the top element of the tree, the tokens that
    # refer to a written token are written too, so that they take the value without Nova.
    dep = set()
    if DOC and DOC.startswith('shadow:'):
        while True:
            more = {d.prop for d in decls if d.prop.startswith('--') and d.nova is not True and d.prop not in dep
                    and set(re.findall(r'var\(\s*(--[-\w]+)', d.val)) & (touched | dep)}
            if not more:
                break
            dep |= more
        touched |= dep
    by = {}
    for d in decls:
        if d.prop in touched:
            s = norm_sel(d.sel)
            if s:
                by.setdefault((family(d.file), s, d.prop), []).append(d)
    keys, missing, exact, novaonly = {}, [], set(), []
    # keys of switched selectors whose element is named by one simple selector (wide), and the
    # compounds of several ids and classes the other keys come from (.close-icon.findbar-closebutton)
    wide, narrow = {}, {}
    for (fam, s, prop), ds in by.items():
        if not any(d.nova is not None for d in ds) and prop not in dep:
            continue
        on = sorted((d for d in ds if d.nova is not False), key=rank)
        off = sorted((d for d in ds if d.nova is not True), key=rank)
        if [(d.val, d.conds) for d in on] == [(d.val, d.conds) for d in off] and prop not in dep:
            continue
        if not off:
            missing.append((on[-1].file, s, prop, on[-1].val))
            novaonly.extend(d for d in on if d.nova is True)
        for p2 in (prop,) + shorthands(prop):  # the shorthands set the property too
            ks = keys.setdefault(p2, set())
            exact.add((fam, s, p2))
            for d in ds:
                for x in d.sel:
                    xk = {(family(d.file), k) for k in subjects(x) if strong(k)}
                    ks |= xk
                    comp = plain_compound(x)
                    if comp:
                        for k in xk:
                            narrow.setdefault((p2,) + k, set()).add(comp)
                    else:
                        wide.setdefault(p2, set()).update(xk)
                    # a rule for all elements of a tag (findbar): the rules for that tag
                    if not any(strong(k) for k in subjects(x)):
                        ks |= {(family(d.file), 'tag:' + t) for t in subject_tags(x)}
    # a shorthand written back resets its longhands: write back Firefox's longhands too
    for q in {d.prop for d in decls}:
        for sh in shorthands(q):
            if sh in keys:
                keys.setdefault(q, set()).update(keys[sh])
                wide.setdefault(q, set()).update(wide.get(sh, ()))
                for k, v in list(narrow.items()):
                    if k[0] == sh:
                        narrow.setdefault((q,) + k[1:], set()).update(v)
    # every declaration of those properties Firefox has without Nova in the same file (the
    # design token files count as one) with a selector for the same element, so that the
    # declarations for other states of the element keep their place
    # (author !important declarations come after all others, in reverse layer order)
    # A rule Firefox has for one of these elements under another name
    # (#select-translations-panel-header-row, which is also a .panel-header) would lose to the
    # !important declarations: it is written too, for the elements with both names only. The
    # names of the elements are known for the browser window.
    wanted, hosts = [], {}
    window = elements() if DOC is None else None
    others = []
    for d in decls:
        if d.nova is True or d.prop not in keys:
            continue
        imp = '!important' in d.val
        for x in d.sel:
            if x.startswith(':host'):
                continue
            # a selector for elements of one tag only (button, label) would reach every such
            # element: only the selectors Firefox switches themselves, and for a switched rule
            # of one tag (.browserContainer > findbar), the other rules of that tag but the bare one
            xk = {(family(d.file), k) for k in subjects(x) if strong(k)}
            hit = xk & keys[d.prop]
            ys = [x]
            # a rule met only through a compound of several ids and classes that it does not
            # name whole (.close-icon for .close-icon.findbar-closebutton) is written for that
            # compound only: written for all its elements, it would beat the other rules of
            # those elements (.tab-close-button)
            if hit and not hit & wide.get(d.prop, set()) \
                    and (family(d.file), norm_sel(d.sel), d.prop) not in exact:
                comps = set().union(*(narrow.get((d.prop,) + k, set()) for k in hit))
                if not any(set(re.findall(r'[#.][-\w]+', c)) <= {k for _, k in xk} for c in comps):
                    ys = [restrict(x, c) for c in sorted(comps)]
            if hit \
                    or ({(family(d.file), 'tag:' + t) for t in subject_tags(x)} & keys[d.prop]
                        and not re.fullmatch(r'([-\w*]*\|)?[-\w]+', x)) \
                    or (family(d.file), norm_sel(d.sel), d.prop) in exact:
                r = rank(d)[0]
                for y in ys:
                    wanted.append(((1, -r) if imp else (0, r), specificity(x), d.order, y, d))
                # a component's token file also sets its tokens on :host, the element of the
                # component, which its children inherit from (moz-page-nav.tokens.css: moz-page-nav), and on
                # the elements of the components that extend it (container-select)
                m = re.match(r'toolkit/content/widgets/.*/([-a-z]+)\.tokens\.css$', d.file)
                if m and x == ':root' and any(y.startswith(':host') for y in d.sel):
                    wanted.append(((1, -r) if imp else (0, r), specificity(x), d.order,
                                   ', '.join(element_tags(m.group(1))), d))
                    hosts.setdefault(d.file, set()).add(d.prop)
            elif window and not d.prop.startswith('--') and not OTHER_PAGES.search(d.file) \
                    and not re.fullmatch(r'([-\w*]*\|)?[-\w]+', x):
                others.append((((1, -rank(d)[0]) if imp else (0, rank(d)[0]), specificity(x), d.order), x, d))
    # the component's own rules for its element (:host, :host([type="vibrant"])) come after its
    # tokens (they are not in a layer): written for the element too, after those tokens
    for f, props in hosts.items():
        css = f.replace('.tokens.css', '.css')
        if not os.path.isfile(os.path.join(TREE, css)):
            continue
        own, _, _ = load(TREE, [css])
        tag = re.search(r'([-a-z]+)\.css$', css).group(1)
        for d in own:
            if d.nova is True or d.prop not in props:
                continue
            for x in d.sel:
                m = re.fullmatch(r':host(?:\((.*)\))?', x)
                if m:
                    y = ', '.join(t + (m.group(1) or '') for t in element_tags(tag))
                    wanted.append(((0, len(layers) + 2), specificity(y), d.order, y, d))
    # a property Firefox sets only with Nova, on an element Firefox also styles without Nova:
    # without Nova no rule of these files sets it, so it takes its initial or inherited value
    # (unset), before the declarations written back above. Only for properties Firefox's
    # built-in style sheets (xul.css, html.css) do not set: display or overflow set back to
    # their initial values would break XUL boxes. Of the custom properties, the design tokens
    # Firefox has without Nova (in the browser window or in pages) and the ones a rule of these
    # files sets without Nova (--tab-group-label-size): unset, the element takes the value of
    # its parent as without Nova; the other ones are used only by rules of Nova. The address bar results (view-nova.css, a file only Nova loads) are
    # HTML elements that the built-in style sheets leave alone: there every property but display
    # and overflow (which nova_classic_appearance_extra.css handles) is set back.
    classic = {(family(d.file), k) for d in decls if d.nova is not True
               for x in d.sel for k in subjects(x) if strong(k)}
    own_vars = {d.prop for d in decls if d.nova is not True and d.prop.startswith('--')}
    # the PDF viewer is a page of HTML elements whose style sheet is viewer.css alone: a property
    # only Nova sets there, on an element no rule of viewer.css sets it on without Nova, takes the
    # value of the built-in style sheets (revert) as without Nova. A rule without Nova counts when
    # its subject has a name of the Nova rule's subject, the same pseudo-element, and its ids and
    # classes (outside :not()) are all in the Nova rule (.dialog .mainContainer button is not
    # .popupMenu > button); a property counts for the sides it sets (padding-inline is not
    # padding-block)
    def pseudo(x):
        m = re.search(r'::[-a-z]+', last_compound(x))
        return m.group(0) if m else ''

    def names(x):
        return set(re.findall(r'[#.][-\w]+', re.sub(r':not\((?:[^()]|\([^()]*\))*\)', '', x)))

    def sides(prop):
        """(group, axes) of a property: padding-inline-start: ('padding', {'inline'})"""
        m = re.fullmatch(r'(margin|padding|inset|scroll-margin|scroll-padding)(?:-(.*))?', prop) or \
            re.fullmatch(r'(border)(?:-(.*?))?(?:-(?:width|style|color))?', prop)
        if not m or (prop.startswith('border') and 'radius' in prop):
            return prop, {''}
        part = m.group(2) or ''
        axes = {'block'} if re.match(r'(top|bottom|block)', part) else \
            {'inline'} if re.match(r'(left|right|inline)', part) else {'block', 'inline'}
        return m.group(1), axes

    pdf_off = [(set(subjects(x)), pseudo(x), names(x), e.prop, x) for e in decls
               if e.file == PDFJS and e.nova is not True for x in e.sel]

    def related(a, b):
        (ga, xa), (gb, xb) = sides(a), sides(b)
        return a == b or a in shorthands(b) or b in shorthands(a) or (ga == gb and xa & xb)
    for d in novaonly:
        pdf = d.file == PDFJS and not d.prop.startswith('--')
        whole = WHOLE.get(d.file) and not d.prop.startswith('--') and not re.match(r'(display|overflow)\b', d.prop)
        plain = UNSET.fullmatch(d.prop) or d.prop in OFF_TOKENS or d.prop in own_vars or whole
        for x in d.sel:
            if x.startswith(':host'):
                continue
            ks = set(subjects(x)) - {'*'}
            # a rule of the same selector is written back after the reverted shorthand
            if pdf and ks and not any(ks & s and ps == pseudo(x) and n <= names(x) and related(d.prop, p)
                                       and not (y == x and p in touched and p != d.prop)
                                       for s, ps, n, p, y in pdf_off):
                val = 'revert'
            elif plain and {(family(d.file), k) for k in subjects(x) if strong(k)} & classic:
                val = 'unset'
            else:
                continue
            u = Decl()
            u.sel, u.prop, u.val, u.conds, u.nova, u.layer, u.order, u.file = \
                d.sel, d.prop, val, d.conds, None, None, d.order, d.file
            wanted.append(((-1, 0), (0, 0, 0), d.order, x, u))
    if window:
        sets = window[0]
        # for each property and element, the first place in the cascade a declaration written
        # for it has, and the names the written rules know the element by
        place, known = {}, {}
        for w in wanted:
            if w[4].prop.startswith('--'):
                continue
            ks = {k if strong(k) else 'tag:' + k for k in subjects(w[3])}
            for n in reached(w[3], window):
                # a shorthand resets its longhands, a longhand only itself
                at = (w[4].prop, n)
                place[at] = min(place.get(at, w[:3]), w[:3])
                known.setdefault(at, set()).update(ks & sets[n])
        for key, x, d in others:
            met = set()
            for n in reached(x, window):
                for p in (d.prop,) + shorthands(d.prop):
                    if place.get((p, n), key) < key:
                        met |= known[p, n]
            own = {'tag:' + t for t in subject_tags(x)}
            for n in [None] if met & own else sorted(met):
                wanted.append(key + (x if n is None else restrict(x, n.removeprefix('tag:')), d))
    wanted.sort(key=lambda w: w[:3])
    return [(w[3], w[4]) for w in wanted], missing


# ---------------------------------------------------------------- private windows
# With Nova, LightweightThemeConsumer gives a private window with an in-app theme the theme
# firefox-privatewindow@mozilla.org: the root gets lwtheme, lwtheme-*, lwt-* attributes and the
# theme's colors in its style attribute. Without Nova the window keeps its theme (in its dark
# variant) and none of these. Rules with these attributes therefore match differently there.
PRIVATE = '[theme-effective-id="firefox-privatewindow@mozilla.org"]'
THEME_ATTR = re.compile(r'\[\s*(lwtheme(?:-[-\w]+)?|lwt-[-\w]+|theme-effective-id)\s*([~|^$*]?=\s*[^\]]*)?\]')


def compounds(sel):
    """[(combinator before it, compound)] of one complex selector"""
    out, buf, comb, depth, i = [], [], '', 0, 0
    while i < len(sel):
        c = sel[i]
        if c in '([':
            depth += 1
        elif c in ')]':
            depth -= 1
        if depth == 0 and c in ' >+~':
            j = i
            while j < len(sel) and sel[j] in ' >+~':
                j += 1
            if buf:
                out.append((comb, ''.join(buf))); buf = []
            comb = sel[i:j].strip() or ' '
            i = j
            continue
        buf.append(c); i += 1
    if buf:
        out.append((comb, ''.join(buf)))
    return out


def simples(comp):
    """the simple selectors of one compound"""
    out, i, n = [], 0, len(comp)
    while i < n:
        j = i + 1
        if comp[i] == '[':
            d = 0; j = i
            while j < n:
                if comp[j] == '[': d += 1
                elif comp[j] == ']':
                    d -= 1
                    if d == 0: break
                j += 1
            j += 1
        elif comp[i] == ':':
            j = i + (2 if comp.startswith('::', i) else 1)
            while j < n and re.match(r'[-\w]', comp[j]): j += 1
            if j < n and comp[j] == '(':
                d = 0
                while j < n:
                    if comp[j] == '(': d += 1
                    elif comp[j] == ')':
                        d -= 1
                        if d == 0: break
                    j += 1
                j += 1
        else:
            while j < n and comp[j] not in '.#[:': j += 1
        out.append(comp[i:j]); i = j
    return out


# the theme attributes of the root of a private window with the private window theme
# (LightweightThemeConsumer: dark colors, light icons_attention)
PRIVATE_ATTRS = {'lwtheme': '', 'lwtheme-brighttext': '', 'lwt-newtab-brighttext': '',
                 'lwt-toolbar': 'dark', 'lwt-tab-selected': 'dark', 'lwt-toolbar-field': 'dark',
                 'lwt-toolbar-field-focus': 'dark', 'lwt-popup': 'dark', 'lwt-sidebar': 'dark',
                 'lwt-icon-fill-attention': 'light',
                 'theme-effective-id': 'firefox-privatewindow@mozilla.org'}


def theme_attr_matches(s, attrs):
    m = THEME_ATTR.fullmatch(s)
    if m.group(1) not in attrs:
        return False
    if not m.group(2):
        return True
    v = re.fullmatch(r'=\s*"?([^"]*)"?\s*', m.group(2))
    return bool(v) and v.group(1) == attrs[m.group(1)]


def without_theme(sel, attrs=None):
    """the selector for a root with the theme attributes attrs (None: without them, a private
    window without Nova): None when it cannot match, '' when it always matches"""
    attrs = attrs or {}
    out = []
    for comb, comp in compounds(sel):
        keep = []
        for s in simples(comp):
            if THEME_ATTR.fullmatch(s):
                if theme_attr_matches(s, attrs):
                    continue
                return None
            m = re.fullmatch(r':(not|is|where|-moz-any)\((.*)\)', s, re.S)
            if m and THEME_ATTR.search(m.group(2)):
                items = [without_theme(x, attrs) for x in split_list(m.group(2))]
                if m.group(1) == 'not':
                    if '' in items:
                        return None
                    items = [x for x in items if x is not None]
                    if items:
                        keep.append(':not(' + ', '.join(items) + ')')
                    continue
                if '' in items:
                    continue  # always true
                items = [x for x in items if x is not None]
                if not items:
                    return None
                keep.append(f':{m.group(1)}(' + ', '.join(items) + ')')
                continue
            keep.append(s)
        out.append((comb, ''.join(keep) or '*'))
    s = ''.join((c if c == ' ' else f' {c} ') + p if k else p for k, (c, p) in enumerate(out))
    return '' if s == '*' else s


def in_private(sel):
    """the selector for private windows with the private window theme only"""
    cs = compounds(sel)
    if ':root' in cs[0][1]:
        k = next((i for i, s in enumerate(simples(cs[0][1])) if s.startswith('::')), None)
        head = cs[0][1] if k is None else ''.join(simples(cs[0][1])[:k])
        tail = '' if k is None else ''.join(simples(cs[0][1])[k:])
        cs[0] = ('', head + PRIVATE + tail)
        return ''.join((c if c == ' ' else f' {c} ') + p if k2 else p for k2, (c, p) in enumerate(cs))
    return f':root{PRIVATE} {sel}'


def generate_private(decls, layers):
    """For the private window theme of Nova: every property of an element that a rule with a
    theme attribute (or a theme property in the style attribute) sets, back to the values
    without Nova and without the theme attributes, in Firefox's cascade order. Applies to
    private windows with that theme only."""
    lrank = {n: i for i, n in enumerate(layers)}

    def rank(d):
        return (lrank.get(d.layer, -1) if d.layer else len(layers) + 1, d.order)

    keys = {}
    for d in decls:
        for x in d.sel:
            if x.startswith(':host'):
                continue
            if THEME_ATTR.search(x) or (d.prop in THEME_VARS and ':root' in subjects(x)):
                ks = keys.setdefault(d.prop, set())
                ks |= {k for k in subjects(x) if strong(k)}
                if not any(strong(k) for k in subjects(x)):
                    ks |= {'tag:' + t for t in subject_tags(x)}
    for p in THEME_VARS:
        keys.setdefault(p, set()).add(':root')
    for q in {d.prop for d in decls}:
        for sh in shorthands(q):
            if sh in keys:
                keys.setdefault(q, set()).update(keys[sh])
    wanted = []
    for d in decls:
        if d.nova is True or d.prop not in keys:
            continue
        imp = '!important' in d.val
        for x in d.sel:
            if x.startswith(':host'):
                continue
            y = without_theme(x)
            if y is None:
                continue
            y = y or '*'
            if {k for k in subjects(y) if strong(k)} & keys[d.prop] or {'tag:' + t for t in subject_tags(y)} & keys[d.prop]:
                r = rank(d)[0]
                wanted.append(((1, -r) if imp else (0, r), specificity(y), d.order, in_private(y), d))
    # a property a rule with a theme attribute sets: its initial or inherited value first,
    # as without these rules (only for the properties Firefox's built-in style sheets do not
    # set, as in generate())
    for d in decls:
        if d.nova is False or not THEME_ATTR.search(' '.join(d.sel)):
            continue
        if not (UNSET.fullmatch(d.prop) or d.prop in ('color', 'color-scheme', 'fill', 'stroke')
                or d.prop.startswith('--')):
            continue
        for x in d.sel:
            y = None if x.startswith(':host') else without_theme(x, PRIVATE_ATTRS)
            if y is None or not THEME_ATTR.search(x):
                continue
            u = Decl()
            u.sel, u.prop, u.val, u.conds, u.nova, u.layer, u.order, u.file =                 d.sel, d.prop, 'unset', d.conds, None, None, d.order, d.file
            wanted.append(((-1, 0), (0, 0, 0), d.order, in_private(y or '*'), u))
    # the theme's properties in the style attribute: none without the theme
    for p in sorted(THEME_VARS):
        u = Decl()
        u.sel, u.prop, u.val, u.conds, u.nova, u.layer, u.order, u.file = (':root',), p, 'initial', (), None, None, -1, ''
        wanted.append(((-1, 0), (0, 0, 0), -1, in_private(':root'), u))
    wanted.sort(key=lambda w: w[:3])
    return [(w[3], w[4]) for w in wanted]


def chrome_only(v):
    """env(hairline) works only in Firefox's own style sheets; it is one device pixel, which
    Firefox's rules round up to 1px or use as the thinnest border."""
    return v.replace('env(hairline)', '1px')


THEME_VARS = set()  # custom properties a theme can set in the style attribute of the root


def theme_vars(tree):
    """the properties LightweightThemeConsumer sets (its own list and ThemeVariableMap) and the
    theme_experiment properties of the built-in themes"""
    files = [os.path.join(tree, 'toolkit', 'modules', 'LightweightThemeConsumer.sys.mjs'),
             os.path.join(tree, 'browser', 'themes', 'ThemeVariableMap.sys.mjs')]
    files += glob.glob(os.path.join(tree, 'browser', 'themes', 'addons', '*', 'manifest*.json'))
    names = set()
    for f in files:
        names.update(re.findall(r'"(--[a-z0-9-]+)"', open(f, encoding='utf-8').read()))
    if len(names) < 30:
        raise SystemExit('too few theme properties found: is the tree complete?')
    return names


def theme_guard(sel, prop):
    """A theme (LightweightThemeConsumer, theme experiments) sets custom properties in the style
    attribute of the root. That value beats every style sheet rule without !important, so a
    rule of this module (!important) must not apply where the theme has set the property."""
    if prop not in THEME_VARS or PRIVATE in sel:
        return sel
    guard = f':not([style^="{prop}:"], [style*=" {prop}:"])'
    out = []
    for p in split_list(sel):
        depth, k = 0, len(p)
        for i, ch in enumerate(p):
            if ch in '([': depth += 1
            elif ch in ')]': depth -= 1
            elif depth == 0 and p.startswith('::', i):
                k = i; break
        out.append(p[:k] + guard + p[k:])
    return ', '.join(out)


def root_guard(sel, root):
    """the selector for the elements of the documents whose root matches root"""
    out = []
    for part in split_list(sel):
        m = re.match(r'(:root|html)(?![\w-])', part)
        out.append(root + part[m.end():] if m else root + ' ' + part)
    return ', '.join(out)


def shadow_guard(sel, root, host=False):
    """the selector for the elements of the shadow tree under root (its top element): :host is
    root itself, and so is a bare :root (the design tokens are declared on
    ":root, :host(.anonymous-content-host)", which load() keeps as :root); other selectors of
    :root and html match nothing in a shadow tree, except the :root that in_document() puts
    before a bare tag. host: the declaration's rule also has a :host selector
    (":root:is([theme-in-app], :not([lwtheme])), :host(.anonymous-content-host)"): its :root
    compound is the host too."""
    out = []
    for part in split_list(sel):
        if host and part.startswith(':root'):
            depth, k = 0, len(part)
            for i, ch in enumerate(part):
                if ch in '([': depth += 1
                elif ch in ')]': depth -= 1
                elif depth == 0 and ch in ' >+~':
                    k = i; break
            out.append(root + part[k:])
            continue
        m = re.match(r':host(\([^()]*\))?(?![\w-])', part)
        if m:
            out.append(root + part[m.end():])
            continue
        m = re.match(r'(:root|html)(?![\w-])', part)
        if m:
            if part[m.end():m.end() + 1] in ('', ' '):
                out.append(root + part[m.end():])
            continue
        out.append(part if part.startswith(root) and not re.match(r'[\w-]', part[len(root):len(root) + 1])
                   else root + ' ' + part)
    return ', '.join(out)


# the HTML controls that components have in their shadow trees
CONTROL = re.compile(r'(?:html\|)?(button|input|select|textarea|label|a|h[1-6]|p|img)(?![-\w])')


def in_document(sel):
    """a selector for a bare HTML tag (button:where(:hover)) for the document's own elements only:
    user style sheets reach the shadow trees too, where Firefox's rule does not apply; the
    descendant combinator does not cross into them"""
    s = sel.strip()
    if last_compound(s) == s and CONTROL.match(s) and not any(strong(k) for k in subjects(s)):
        return ':root ' + s
    return sel


def emit(wanted, out_path, version):
    """wanted: [(@-moz-document condition or None, selector, declaration)]"""
    lines = [
        '/* Firefox userChrome.css / userContent.css tweaks ****************************************/',
        '/* Github: https://github.com/run-jp/CustomCSSforFx *************************************/',
        '/****************************************************************************************/',
        '',
        '/* Firefox with browser.nova.enabled = true: give back the values Firefox uses with',
        f'   browser.nova.enabled = false. Generated by tools/nova_classic.py from Firefox {version}; do not edit by hand. */',
        '',
        # the prefixes Firefox's style sheets use in selectors (xul|findbar)
        '@namespace html url("http://www.w3.org/1999/xhtml");',
        '@namespace xul url("http://www.mozilla.org/keymaster/gatekeeper/there.is.only.xul");',
        '',
    ]
    prev = None
    for doc, sel, d in wanted:
        if not (doc and doc.startswith('shadow:')):  # a theme does not set the tokens of a shadow tree
            sel = theme_guard(sel, d.prop)
        # Firefox's rule for a bare tag loses to the rules a window has for its own buttons, an
        # !important one does not: only in the browser window, whose elements the tool knows
        # (so do the rules of the bookmark panel, whose parts the Library and the bookmark window
        # have with the same names, without this style sheet)
        if doc is None and (any(in_document(x) != x for x in split_list(sel)) or (d.file or '').endswith('/places/editBookmarkPanel.css')):
            doc = 'url("chrome://browser/content/browser.xhtml")'
        sel = ', '.join(in_document(x) for x in split_list(sel))
        # an !important declaration would also show the elements Firefox hides with [hidden]
        if d.prop == 'display' and not d.val.startswith('none'):
            sel = ', '.join(restrict(x, ':not([hidden])') for x in split_list(sel))
        if doc and doc.startswith('root:'):
            sel = root_guard(sel, doc[5:])
            doc = None
        elif doc and doc.startswith('shadow:'):
            sel = shadow_guard(sel, doc[7:], any(x.startswith(':host') for x in d.sel))
            doc = None
            if not sel:
                continue
        conds = ((f'@-moz-document {doc}',) if doc else ()) + ('@media ' + NOVA,) + d.conds
        head = (conds, sel)
        if head != prev:
            if prev is not None:
                lines.append(close)
            ind = ''
            opens = []
            for c in conds:
                opens.append(ind + c + ' {')
                ind += '  '
            opens.append(ind + zero(sel) + ' {')
            lines.extend(opens)
            close = '\n'.join('  ' * (len(conds) - k) + '}' for k in range(len(conds) + 1))
            dind = ind + '  '
            prev = head
        val = d.val.replace('!important', '').strip()
        lines.append(f'{dind}{d.prop}: {chrome_only(val)} !important;')
    if prev is not None:
        lines.append(close)
    open(out_path, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')


def main():
    global DOC, TREE
    a = sys.argv[1:]
    report = None
    if '--report' in a:
        i = a.index('--report'); report = a[i + 1]; del a[i:i + 2]
    tree, target, out = a
    TREE = tree
    version = os.path.basename(os.path.normpath(tree))
    # the values without Nova come from this tree: stop when it has none (procedure 5.1: then the
    # values come from the last version that still had them)
    for f, on in WHOLE.items():
        if not on and target == 'chrome' and not os.path.isfile(os.path.join(tree, f)):
            sys.exit(f'{f} is not in {tree}: this tree has no look without Nova to give back')
    OFF_TOKENS.update(off_tokens(tree))
    THEME_VARS.update(theme_vars(tree))
    wanted, missing, used, n, n_off = [], [], [], 0, 0
    for doc, files in documents(tree, target):
        DOC = doc
        decls, layers, u = load(tree, files)
        if doc == PDFJS_GUARD:
            for d in decls:
                if d.file != PDFJS:
                    d.conds = ('@media -moz-pref("pdfjs.enableNova")',) + tuple(d.conds)
        w, m = generate(decls, layers)
        if not wanted:
            first = {(sel, d.prop, d.val, d.conds) for sel, d in w}
        elif PLATFORM not in files and 'chrome://' not in doc and not doc.startswith(('root:', 'shadow:')):  # the rules the first document (all about: pages) already has
            w = [(sel, d) for sel, d in w if (sel, d.prop, d.val, d.conds) not in first]
        wanted += [(doc, sel, d) for sel, d in w]
        if target == 'chrome' and doc is None:
            pw = generate_private(decls, layers)
            wanted += [(doc, sel, d) for sel, d in pw]
            print(f'private windows: {len(pw)}')
        missing += [(doc or 'browser window',) + x for x in m]
        used += [p for p in u if p not in used]
        n += len(decls)
        n_off += sum(1 for d in decls if d.nova is False)
    if target == 'content':
        decls, _, _ = load(tree, [PDFJS])
        for d in decls:
            if d.nova is not True and d.prop.startswith('--') and REL_URL.search(d.val):
                v = Decl()
                v.sel, v.prop, v.val, v.conds, v.nova, v.layer, v.order, v.file =                     d.sel, d.prop, absolute_urls(d.val, PDFJS_BASE), d.conds, None, None, d.order, d.file
                wanted += [(PDFJS_GUARD, x, v) for x in d.sel]
    if not n_off:
        sys.exit(f'no declaration for the look without Nova in {tree}: this tree has no look without Nova to give back')
    # user style sheets ignore ::part(): those declarations cannot be given back from here
    # (nova_classic_appearance_extra.css reaches some of them inside the shadow tree)
    parts = sorted({(doc or 'browser window', d.file, sel, d.prop) for doc, sel, d in wanted if '::part(' in sel})
    wanted = [(doc, sel, d) for doc, sel, d in wanted if '::part(' not in sel]
    emit(wanted, out, version)
    print(f'{len(used)} files, {n} declarations, {len(wanted)} written, {len(missing)} without a value outside Nova, '
          f'{len(parts)} through ::part() not written')
    if report:
        with open(report, 'w', encoding='utf-8', newline='\n') as f:
            f.write('# files\n' + '\n'.join(used) + '\n\n# set only while browser.nova.enabled is true (document, file, selector, property, value)\n')
            for m in sorted(set(missing)):
                f.write('\t'.join(m) + '\n')
            f.write('\n# through ::part(), which user style sheets ignore: not written (document, file, selector, property)\n')
            for m in parts:
                f.write('\t'.join(m) + '\n')


if __name__ == '__main__':
    main()
