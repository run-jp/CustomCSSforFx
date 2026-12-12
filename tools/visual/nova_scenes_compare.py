# usage: python3 -I tools/visual/nova_scenes_compare.py <off output> <on output> [--skip prop,prop]
# Compares two outputs of nova_scenes.js (scene.py run, Nova off and on): for each scene, the
# elements recorded on one side only and, for the elements on both sides, every value that
# differs. "rect" is the element's box (x, y, width, height). --skip leaves properties out, such
# as rect,width,height to see the cause of a shift without the elements it moves.
# Tab group ids differ from run to run; they are compared as one name.
import json
import re
import sys

P = ['rect', 'display', 'position', 'box-sizing', 'width', 'height', 'min-width', 'min-height',
     'margin-top', 'margin-right', 'margin-bottom', 'margin-left', 'padding-top', 'padding-right',
     'padding-bottom', 'padding-left', 'border-top-width', 'border-right-width',
     'border-bottom-width', 'border-left-width', 'border-top-color', 'border-left-color',
     'border-right-color', 'border-bottom-color', 'border-top-left-radius',
     'border-bottom-right-radius', 'background-color', 'background-image', 'color', 'fill',
     'font-size', 'font-weight', 'line-height', 'align-items', 'align-self', 'justify-content',
     'flex-grow', 'flex-shrink', 'flex-basis', 'gap', 'text-align', 'white-space', 'text-overflow',
     'opacity', 'visibility', 'cursor', 'order', 'outline-width', 'box-shadow', 'list-style-image',
     '-moz-context-properties']


def load(path):
    text = open(path, encoding='utf-8', errors='replace').read()
    i = text.find('OUT\n')
    if i < 0:
        sys.exit(f'{path}: no OUT line')
    data = json.loads(text[i + 4:].strip().splitlines()[0])
    out = {}
    for scene, m in data.items():
        if 'e' in m or scene in ('notif-shadow', 'pp'):
            out[scene] = m
            continue
        out[scene] = {re.sub(r'#\d{6,}-\d+', '#G', k): re.sub(r'file:///.*?/chrome/', 'file:///<profile>/chrome/', v) for k, v in m.items()}
    return out


def main():
    args = sys.argv[1:]
    skip = set()
    if '--skip' in args:
        i = args.index('--skip')
        skip = set(args[i + 1].split(','))
        del args[i:i + 2]
    if len(args) != 2:
        sys.exit('usage: nova_scenes_compare.py <off output> <on output> [--skip prop,prop]')
    a, b = load(args[0]), load(args[1])
    total = 0
    for sc in sorted(set(a) | set(b)):
        A, B = a.get(sc, {}), b.get(sc, {})
        if sc.endswith('-EXC') or 'e' in A or 'e' in B:
            print(f'## {sc}: error {A.get("e")} / {B.get("e")}')
            continue
        if sc in ('notif-shadow', 'pp'):
            diff = sorted(k for k in set(A) | set(B) if A.get(k) != B.get(k))
            print(f'## {sc}: {len(diff)} differ (inside the shadow tree or the panel itself)')
            for k in diff:
                print(f'   {k}\n      off {A.get(k)}\n      on  {B.get(k)}')
            continue
        only_a, only_b = sorted(set(A) - set(B)), sorted(set(B) - set(A))
        lines = []
        for k in sorted(set(A) & set(B)):
            va, vb = A[k].split('|'), B[k].split('|')
            d = [f'{P[i]}: {va[i]} -> {vb[i]}' for i in range(min(len(P), len(va), len(vb)))
                 if va[i] != vb[i] and P[i] not in skip]
            if d:
                lines.append(f'   {k}\n' + ''.join(f'      {x}\n' for x in d))
        total += len(lines) + len(only_a) + len(only_b)
        print(f'## {sc}: {len(lines)} changed, {len(only_a)} only off, {len(only_b)} only on')
        for k in only_a:
            print(f'   - only off: {k}')
        for k in only_b:
            print(f'   + only on: {k}')
        print(''.join(lines), end='')
    print(f'total: {total}')


if __name__ == '__main__':
    main()
