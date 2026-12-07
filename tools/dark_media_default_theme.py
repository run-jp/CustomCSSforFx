# usage: python3 -I tools/dark_media_default_theme.py <css file>... [--check]
# In the given modules, the rules inside "@media (-moz-content-prefers-color-scheme: dark)" and
# "@media (prefers-color-scheme: dark)" blocks that start with
#   :root[lwtheme]:not([style*='--lwt-header-image'])
# start with :root:not([style*='--lwt-header-image']) instead, so they apply to every dark theme
# without a header image: the default theme in dark mode sets no [lwtheme].
# Rules outside those blocks, and rules naming [lwtheme-brighttext], are left alone.
# With --check nothing is written: exit 1 if a file still has such a rule.
import re, sys

OLD = ":root[lwtheme]:not([style*='--lwt-header-image'])"
NEW = ":root:not([style*='--lwt-header-image'])"
DARK = re.compile(r'@media\s*\((?:-moz-content-)?prefers-color-scheme:\s*dark\)\s*\{')


def rewrite(text):
    out, i, n = [], 0, 0
    for m in DARK.finditer(text):
        if m.start() < i:
            continue
        # the block ends at its matching brace
        depth, j = 1, m.end()
        while depth and j < len(text):
            depth += {'{': 1, '}': -1}.get(text[j], 0)
            j += 1
        block = text[m.start():j]
        n += block.count(OLD)
        out.append(text[i:m.start()] + block.replace(OLD, NEW))
        i = j
    out.append(text[i:])
    return ''.join(out), n


def main():
    args = [a for a in sys.argv[1:] if a != '--check']
    check = len(args) != len(sys.argv) - 1
    left = 0
    for path in args:
        with open(path, encoding='utf-8', newline='') as f:
            text = f.read()
        new, n = rewrite(text)
        if n:
            left += n
            print(f'{path}: {n}')
            if not check:
                with open(path, 'w', encoding='utf-8', newline='') as f:
                    f.write(new)
    if check and left:
        sys.exit(1)


if __name__ == '__main__':
    main()
