# usage: python3 -I tools/nova_rows.py <module .css> ...
#
# Address bar results have one structure without Nova and another with it (see nova_rows() in
# tools/nova_classic.py). With Nova, nova_classic_appearance_extra.css lays the Nova boxes out like
# the rows without Nova, so a rule a module writes for the rows without Nova does the same with
# Nova once it also names the Nova elements. For every selector of the given files that names the
# parts of a row without Nova (.urlbarView-no-wrap, the url or favicon under .urlbarView-row-inner,
# [rich-suggestion]), this tool adds the same selector for the Nova structure to the rule's
# selector list, right after it. A :not([rich-suggestion]) of the kept selector also leaves out the
# rich rows of Nova (not_rich() in tools/nova_classic.py). Rich-row lists of the Nova selectors that
# differ from RICH_NOVA (STALE) are replaced with it. Running it again adds nothing.
import importlib.util, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('nova_classic', os.path.join(HERE, 'nova_classic.py'))
nc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nc)

INNER = '.urlbarView-row-inner'


def split_top(s):
    """split a selector list at its top-level commas, keeping each item's text (with spaces)"""
    out, depth, start, i = [], 0, 0, 0
    while i < len(s):
        c = s[i]
        if s.startswith('/*', i):  # a comment inside the list
            j = s.find('*/', i + 2)
            i = len(s) if j < 0 else j + 2
            continue
        if c in '([':
            depth += 1
        elif c in ')]':
            depth -= 1
        elif c == ',' and depth == 0:
            out.append(s[start:i]); start = i + 1
        i += 1
    out.append(s[start:])
    return out


def mapped(item, parents, guard=True):
    """the Nova form of one selector (nested rules: in the context of the parent selectors)"""
    sel = ' '.join(re.sub(r'/\*.*?\*/', ' ', item, flags=re.S).split())
    if not sel:
        return None
    chain = ' '.join(parents + [sel])
    if 'dynamicType' in chain or 'urlbarView-dynamic' in chain:
        return None
    # a nested selector that starts with a combinator, inside a rule for .urlbarView-row-inner:
    # map it with that parent, then take the parent off again
    ctx = parents and sel[0] in '>+~' and parents[-1].rstrip().endswith(INNER)
    m = nc.nova_rows(INNER + ' ' + sel if ctx else sel, guard, plain_rows=not nc.names_rich(chain))
    if ctx:
        if not m.startswith(INNER + ' '):
            return None
        m = m[len(INNER) + 1:]
    return m if m != sel else None


def process(text):
    out, i, n = [], 0, len(text)
    stack = []  # selector of each open block (None for @-rules and declaration blocks)
    start = 0  # start of the current prelude
    while i < n:
        if text.startswith('/*', i):
            j = text.find('*/', i + 2)
            i = n if j < 0 else j + 2
            continue
        c = text[i]
        if c in '"\'':
            j = i + 1
            while j < n and text[j] != c:
                j += 2 if text[j] == '\\' else 1
            i = j + 1
            continue
        if c == '{':
            prelude = text[start:i]
            p = prelude.strip()
            body = re.sub(r'^(\s*/\*.*?\*/\s*)+', '', p, flags=re.S)
            if p.startswith('@') or body.startswith('@'):
                out.append(text[start:i + 1])
                stack.append(None)
            else:
                parents = [s for s in stack if s]
                # comments and blank lines before the selector stay as they are: a comma in a
                # comment is not a selector separator
                head = re.match(r'(?:\s|/\*.*?\*/)*', prelude, re.S).end()
                head -= len(re.search(r'[ \t]*$', prelude[:head]).group(0))
                items = split_top(prelude[head:])
                indent = re.match(r'[ \t]*', prelude[head:]).group(0)
                new = []
                ctxp = [' '.join(parents)] if parents else []
                norm = lambda x: ' '.join(re.sub(r'/\*.*?\*/', ' ', x, flags=re.S).split())
                # copies written earlier (with another guard or none): dropped, the current copy
                # replaces them
                plain = {mapped(x, ctxp, False) for x in items if nc.GUARD_MARK not in x} - {None}
                end = items[-1][len(items[-1].rstrip()):]  # the space before {
                items = [x for x in items if norm(nc.strip_guard(x)) not in plain]
                items[-1] = items[-1].rstrip() + end
                for it in items:
                    new.append(nc.not_rich(it))
                    m = mapped(it, [' '.join(parents)] if parents else [])
                    if m and ('/*' in m or '*/' in m or '{' in m or ';' in m):
                        sys.exit(f'not a selector: {m!r}')
                    if m and not any(' '.join(re.sub(r'/\*.*?\*/', ' ', x, flags=re.S).split()) == m for x in items):
                        tail = it[len(it.rstrip()):]
                        new[-1] = new[-1].rstrip()
                        new.append('\n' + indent + m + tail)
                out.append(prelude[:head] + ','.join(new) + '{')
                stack.append(' '.join(p.split()))
            i += 1
            start = i
            continue
        if c == '}':
            out.append(text[start:i + 1])
            if stack:
                stack.pop()
            i += 1
            start = i
            continue
        if c == ';':
            out.append(text[start:i + 1])
            i += 1
            start = i
            continue
        i += 1
    out.append(text[start:])
    return ''.join(out)


# rich-row lists that RICH_NOVA no longer is
STALE = (':is([icon-size], [type="rich-search"])',)


def main():
    for p in sys.argv[1:]:
        raw = open(p, 'rb').read().decode('utf-8')
        crlf = '\r\n' in raw
        text = raw.replace('\r\n', '\n')
        res = text
        for old in STALE:
            res = res.replace(old, nc.RICH_NOVA)
        res = process(res)
        if res != text:
            open(p, 'wb').write((res.replace('\n', '\r\n') if crlf else res).encode('utf-8'))
            print('changed', p)


if __name__ == '__main__':
    main()
