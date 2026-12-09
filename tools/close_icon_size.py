# usage: python3 -I tools/close_icon_size.py [--check]
# Every close_icon_*.css module replaces the close icon with images of 16 or 20px (32 or 40px on
# high-DPI screens). Firefox sizes the icon by the button for most close buttons, but the find bar's
# (width: auto) and the popup notification's let the image keep its own size: 20 to 40px instead of
# 16px. This adds one rule that shows the icon at 16px, before the "* .close-icon {" rule.
# Run again: nothing changes. --check: exit 1 when a module lacks the rule.
import glob, os, sys

RULE = '''/* the icon at the size of Firefox's close icon: the find bar's and the popup notifications' close
   buttons otherwise show the image at its own size (20 to 40px) */
.close-icon > .toolbarbutton-icon,
.close-icon > .button-icon,
.close-icon > .button-box > .button-icon {
  width: 16px !important;
  height: 16px !important;
}

'''
ANCHOR = '* .close-icon {'

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'current', 'css', 'generalui')
bad = 0
for p in sorted(glob.glob(os.path.join(root, 'close_icon_*.css'))):
    raw = open(p, 'rb').read().decode('utf-8')
    crlf = '\r\n' in raw
    s = raw.replace('\r\n', '\n')
    if RULE in s:
        continue
    if '--check' in sys.argv:
        print('missing:', os.path.basename(p)); bad = 1
        continue
    if s.count('\n' + ANCHOR) != 1:
        sys.exit(f'{p}: no single "{ANCHOR}" rule to put the new rule before')
    s = s.replace('\n' + ANCHOR, '\n' + RULE + ANCHOR)
    open(p, 'wb').write((s.replace('\n', '\r\n') if crlf else s).encode('utf-8'))
    print('changed', os.path.basename(p))
sys.exit(bad)
