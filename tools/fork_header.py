# usage: python3 -I tools/fork_header.py <tag name, e.g. firefox-153-2026-12-08> [--check]
# Rewrites the shipped files in current/ for a fork release:
#  - the header of userChrome.css and userContent.css: Firefox version, release name, credit
#    without a URL, link to the fork's releases (the original Github / Change-log lines go)
#  - the module header line "/* Github: https://github.com/aris-t2/customcssforfx ***/" points to
#    the fork, padded to the same width
#  - links to the original project's issues and discussions become "Aris-t2/CustomCSSforFx#NNN"
# With --check nothing is written: exit 1 if the header does not name <tag> or a URL of the
# original project is left (release-zip.sh runs the same check on the tag).
import os, re, sys

FORK = 'https://github.com/run-jp/CustomCSSforFx'
ORIG_URL = re.compile(r'https?://github\.com/aris-t2/', re.I)
TAG = re.compile(r'^firefox-(\d+)-\d{4}-\d{2}-\d{2}$')


def header_lines(tag):
    ver = TAG.match(tag).group(1)
    return [f'  Custom CSS for Firefox {ver}',
            f'  Release: {tag} (unofficial personal fork, compatibility fixes only)',
            '  Based on CustomCSSforFx v4.7.5 by Aris-t2',
            f'  Releases: {FORK}/releases']


def fix_main(text, tag, nl):
    lines = text.split(nl)
    # the header block ends at the first blank line after the title line
    out, i = [], 0
    while i < len(lines) and not lines[i].strip().startswith('Firefox user'):
        out.append(lines[i]); i += 1
    out.append(lines[i]); i += 1
    j = i
    while j < len(lines) and 'Firefox requires the following preference' not in lines[j]:
        j += 1
    # keep the other credit lines (Classic Theme Restorer ...), drop the old version and link lines
    drop = re.compile(r'^\s*(?:(?:Github:|Change-log:|Custom CSS for Firefox|Current version:|Release:|Based on CustomCSSforFx|Releases:).*)?$')
    keep = [l for l in lines[i:j] if not drop.match(l)]
    out += [''] + header_lines(tag) + keep + ['', '']
    out += lines[j:]
    return nl.join(out)


def fix_module(text):
    def line(m):
        old = m.group(0)
        new = f'/* Github: {FORK} '
        return new + '*' * max(len(old) - len(new) - 2, 3) + '*/'
    text = re.sub(r'/\* Github: https://github\.com/aris-t2/customcssforfx \*+/', line, text, flags=re.I)
    text = re.sub(r'https?://github\.com/aris-t2/customcssforfx/(?:issues|discussions)/(\d+)(?:#[\w-]+)?',
                  r'Aris-t2/CustomCSSforFx#\1', text, flags=re.I)
    return text


def check(root, tag):
    bad = []
    for name in ('userChrome.css', 'userContent.css'):
        with open(os.path.join(root, name), encoding='utf-8-sig', newline='') as f:
            if f'Release: {tag} ' not in f.read():
                bad.append(f'{name}: header does not name {tag}')
    for d, _, fs in os.walk(root):
        for fn in fs:
            p = os.path.join(d, fn)
            try:
                with open(p, encoding='utf-8-sig', newline='') as f:
                    t = f.read()
            except UnicodeDecodeError:
                continue
            for k, l in enumerate(t.splitlines(), 1):
                if ORIG_URL.search(l):
                    bad.append(f'{os.path.relpath(p, root)}:{k}: {l.strip()}')
    return bad


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    root = 'current'
    if len(args) == 2:
        root = args[1]
    if not args or not TAG.match(args[0]):
        sys.exit('usage: fork_header.py firefox-<version>-<YYYY-MM-DD> [current dir] [--check]')
    tag = args[0]
    if '--check' in sys.argv:
        bad = check(root, tag)
        for b in bad:
            print(b)
        sys.exit(1 if bad else 0)
    n = 0
    for d, _, fs in os.walk(root):
        for fn in fs:
            if not fn.endswith('.css'):
                continue
            p = os.path.join(d, fn)
            with open(p, 'rb') as f:
                raw = f.read()
            bom = raw.startswith(b'\xef\xbb\xbf')
            t = raw.decode('utf-8-sig')
            nl = '\r\n' if '\r\n' in t else '\n'
            new = fix_module(t)
            if os.path.relpath(p, root) in ('userChrome.css', 'userContent.css'):
                new = fix_main(new, tag, nl)
            if new != t:
                with open(p, 'wb') as f:
                    f.write((b'\xef\xbb\xbf' if bom else b'') + new.encode('utf-8'))
                n += 1
    print(f'{n} files changed')


main()
