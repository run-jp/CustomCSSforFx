#!/usr/bin/env python3
"""usage: zip_css_crlf.py <zip>

Rewrites the release zip in place with CRLF line endings in its .css files,
like the upstream release zips. Other files, the entry order and the entry
metadata (date, permissions) are kept. The repository itself stores LF.
"""
import os
import sys
import zipfile

def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = sys.argv[1]
    tmp = src + '.tmp'
    n = 0
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as zout:
        zout.comment = zin.comment
        for info in zin.infolist():
            data = zin.read(info)
            if not info.is_dir() and info.filename.lower().endswith('.css'):
                data = data.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')
                n += 1
            out = zipfile.ZipInfo(info.filename, info.date_time)
            # git archive leaves the permissions of files empty; writestr would make them 0600
            out.external_attr = info.external_attr or (0o644 << 16)
            out.create_system = info.create_system
            out.compress_type = zipfile.ZIP_STORED if info.is_dir() else zipfile.ZIP_DEFLATED
            zout.writestr(out, data, compresslevel=9)
    os.replace(tmp, src)
    print(f'{src}: {n} .css files with CRLF')

if __name__ == '__main__':
    main()
