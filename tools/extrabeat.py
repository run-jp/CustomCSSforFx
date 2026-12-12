# usage: python3 -I tools/extrabeat.py
#
# Hand-written rules of the nova_classic *_extra.css modules that are not in :where() and beat a
# rule of an option: same id or class, same property (or a part of it), lower specificity in the
# option. The extra modules restore Firefox's own look, so an option has to win: put the selector in
# :where(). A rule listed here stays only if the option's rule is for another element or the value
# has to win (the geometry of tabs in a split view).
#
# Output: selector {property: value} specificity, then the options it beats. No output: nothing found.
import glob, os, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pxkeep import rows, subject_names, specificity, part_of

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'current')
COMMON = {'.toolbarbutton-icon', '.toolbarbutton-text', '.toolbarbutton-1'}
options = {}
for path in sorted(glob.glob(os.path.join(ROOT, 'c*', '**', '*.css'), recursive=True)):
    if 'nova_classic' not in path:
        options[os.path.basename(path)] = rows(path)[0]
for path in sorted(glob.glob(os.path.join(ROOT, 'css', 'generalui', 'nova_classic_*_extra.css'))):
    for (_, sel, prop), value in rows(path)[0].items():
        if not sel or sel.startswith(':where(') or '!important' not in value:
            continue
        names = subject_names(sel)
        names = {n for n in names if n[0] in '#.' and n not in COMMON} or names
        spec, beaten = specificity(sel), {}
        for name, rules in options.items():
            for (_, sel2, prop2), value2 in rules.items():
                if (sel2 != sel and '!important' in value2
                        and (prop2 == prop or part_of(prop, prop2) or part_of(prop2, prop))
                        and names & subject_names(sel2) and specificity(sel2) < spec):
                    beaten.setdefault(name, sel2)
        if beaten:
            print(f'{sel} {{{prop}: {value}}} {spec}')
            for name, sel2 in beaten.items():
                print(f'    {name}: {sel2[:100]}')
