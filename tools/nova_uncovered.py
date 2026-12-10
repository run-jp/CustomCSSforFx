# usage: python3 -I tools/nova_uncovered.py <nova_classic.py --report file> <css file> [<css file> ...]
# Lists the declarations of the report's "set only while browser.nova.enabled is true"
# section that no rule of the given CSS files covers: Nova sets a value there and the
# Nova modules do not give the element back a value of their own. Custom properties are
# left out (the generated module restores them by name, and undefvarcheck.py covers
# references). A declaration counts as covered when a rule of the CSS files sets the same
# property and the element name, ids and classes of that rule's last compound are all in the last
# compound of the report's selector; a rule written for a broader set of elements thus
# covers it too. Pseudo-classes and pseudo-elements are not told apart, so a line left out
# is not proof: the list gives candidates. Pass the generated module and
# nova_classic_appearance_extra.css.
# Output: one line per selector, "file | selector | properties", grouped by file.
import re
import sys
from collections import OrderedDict

SECTION = '# set only while browser.nova.enabled is true'


def split_top(s):
    out, depth, cur = [], 0, ''
    for ch in s:
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        if ch == ',' and depth == 0:
            out.append(cur)
            cur = ''
        else:
            cur += ch
    out.append(cur)
    return [x.strip() for x in out if x.strip()]


def unwrap(sel):
    while True:
        m = re.fullmatch(r':where\((.*)\)', sel.strip(), re.S)
        if not m:
            return sel.strip()
        sel = m[1]


def last_compound(sel):
    sel = re.sub(r':(not|is|where|has)\((?:[^()]|\([^()]*\))*\)', '', sel)
    sel = re.sub(r'::?[-\w]+(\([^()]*\))?', '', sel)
    parts = re.split(r'\s*[ >+~]\s*', sel.strip())
    last = parts[-1] if parts else ''
    tag = re.match(r'[a-zA-Z][-\w]*', last)
    return set(re.findall(r'[#.][-\w]+', last)) | ({tag[0]} if tag else set())


def css_rules(text):
    text = re.sub(r'/\*.*?\*/', '', text, flags=re.S)
    rules = []
    for m in re.finditer(r'([^{};]+)\{([^{}]*)\}', text):
        head = m[1].strip()
        if head.startswith('@'):
            continue
        props = set(re.findall(r'([-\w]+)\s*:', m[2]))
        for s in split_top(head):
            for t in split_top(unwrap(s)):
                tokens = last_compound(unwrap(t))
                if tokens:
                    rules.append((tokens, props))
    return rules


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__ or 'usage: nova_uncovered.py <report> <css> [<css> ...]')
    lines = open(sys.argv[1], encoding='utf-8').read().split('\n')
    start = next(i for i, l in enumerate(lines) if l.startswith(SECTION))
    rules = []
    for p in sys.argv[2:]:
        rules += css_rules(open(p, encoding='utf-8').read())
    groups = OrderedDict()
    total = 0
    for l in lines[start + 1:]:
        if l.startswith('#'):
            break
        f = l.split('\t')
        if len(f) < 5 or f[3].startswith('--'):
            continue
        _, path, sel, prop, _ = f[:5]
        covered = False
        for one in split_top(sel):
            tokens = last_compound(one)
            if any(prop in props and rt <= tokens for rt, props in rules):
                covered = True
                break
        if covered:
            continue
        total += 1
        groups.setdefault((path.split('/')[-1], sel), []).append(prop)
    for (path, sel), props in sorted(groups.items()):
        print(f'{path} | {sel} | {", ".join(sorted(props))}')
    print(f'{total} declarations not covered, {len(groups)} selectors')


if __name__ == '__main__':
    main()
