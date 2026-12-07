#!/usr/bin/env python3
# usage: python3 -I tools/newtab_files.py <Firefox install dir> <Firefox tree>
# The New Tab page's stylesheets (activity-stream.css, nova/activity-stream.css) are built from
# SCSS, and its markup is built into activity-stream.bundle.js; neither is in the Firefox
# repository of every version, so fetch-trees.sh cannot always export them. This copies them
# from the installed build (browser/omni.ja, builtin-addons/newtab/data/) into
# <tree>/browser/extensions/newtab/css/ and data/content/, where the static checks read them.
# omni.ja is an optimized jar that zipfile cannot open: its local file headers are read in order.
import os
import struct
import sys
import zlib

ADDON = 'chrome/browser/builtin-addons/newtab/data/'
# path in the add-on -> path in the tree, under browser/extensions/newtab/
COPY = (('css/', 'css/', '.css'), ('content/activity-stream.bundle.js', 'data/content/activity-stream.bundle.js', ''))


def entries(path):
    data = open(path, 'rb').read()
    i = 0
    while True:
        i = data.find(b'PK\x03\x04', i)
        if i < 0:
            return
        meth, = struct.unpack('<H', data[i + 8:i + 10])
        cs, = struct.unpack('<I', data[i + 18:i + 22])
        nl, el = struct.unpack('<HH', data[i + 26:i + 30])
        name = data[i + 30:i + 30 + nl].decode('utf-8', 'replace')
        start = i + 30 + nl + el
        raw = data[start:start + cs]
        yield name, (zlib.decompress(raw, -15) if meth == 8 else raw)
        i = start + cs if cs else i + 4


def main():
    if len(sys.argv) != 3:
        sys.exit('usage: newtab_files.py <Firefox install dir> <Firefox tree>')
    omni = os.path.join(sys.argv[1], 'browser', 'omni.ja')
    dest = os.path.join(sys.argv[2], 'browser', 'extensions', 'newtab')
    n = 0
    for name, body in entries(omni):
        if not name.startswith(ADDON):
            continue
        rel = name[len(ADDON):]
        for src, to, ext in COPY:
            if rel.startswith(src) and rel.endswith(ext):
                out = os.path.join(dest, *(to + rel[len(src):]).split('/'))
                break
        else:
            continue
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, 'wb') as f:
            f.write(body)
        print(out)
        n += 1
    if not n:
        sys.exit('error: no New Tab files in ' + omni)


main()
