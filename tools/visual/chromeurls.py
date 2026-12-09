# Checks that the chrome:// and resource:// files CustomCSSforFx names exist in a Firefox build.
#   python3 -I tools/visual/chromeurls.py --fx 158-en [--root current]
# Collects every chrome:// and resource:// url() and @import of the CSS files under --root (default:
# current/ of the working tree), comments included: a commented rule is an option a user turns on.
# Starts Firefox --fx with a fresh profile and opens each address (without #fragment or ?query)
# as Firefox itself does; lists the ones Firefox cannot open, with the files and lines that name
# them. Exit 1 when something is missing. tools/refcheck.py checks the relative paths.
import argparse
import os
import re
import shutil
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python -I leaves the script folder off sys.path
import vislib as V

URL = re.compile(r'''(?:url\(\s*|@import\s+)["']?((?:chrome|resource)://[^"')\s]+)''')

PROBE = r"""
const urls = %s, missing = [];
for (const u of urls) {
  try {
    const ch = NetUtil.newChannel({uri: u, loadUsingSystemPrincipal: true});
    const s = ch.open();
    s.close();
  } catch (e) {
    missing.push([u, String(e.name || e.result || e)]);
  }
}
return missing;
"""


def collect(root):
    found = {}
    for d, dirs, names in os.walk(root):
        dirs.sort()
        for n in sorted(names):
            if not n.endswith('.css'):
                continue
            f = os.path.join(d, n)
            rel = os.path.relpath(f, root).replace(os.sep, '/')
            with open(f, encoding='utf-8-sig', errors='replace') as fh:
                for i, line in enumerate(fh, 1):
                    for m in URL.finditer(line):
                        u = re.split(r'[#?]', m.group(1))[0]
                        found.setdefault(u, []).append(f'{rel}:{i}')
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fx', required=True)
    ap.add_argument('--root', default=os.path.join(V.REPO, 'current'))
    a = ap.parse_args()
    found = collect(a.root)
    prof = tempfile.mkdtemp(prefix='ccss-chromeurls-')
    try:
        shutil.copy(os.path.join(V.HERE, 'user.js'), os.path.join(prof, 'user.js'))
        V.stop_fx()
        V.start_fx(a.fx, prof)
        m = V.Marionette()
        time.sleep(3)
        import json
        missing = m.js('const {NetUtil} = ChromeUtils.importESModule("resource://gre/modules/NetUtil.sys.mjs");'
                       + PROBE % json.dumps(sorted(found)))
    finally:
        V.stop_fx()
        shutil.rmtree(prof, ignore_errors=True)
    for u, err in missing:
        print(f'{u} ({err})')
        for w in found[u]:
            print(f'  {w}')
    print(f'{len(found)} addresses, {len(missing)} missing')
    sys.exit(1 if missing else 0)


if __name__ == '__main__':
    main()
