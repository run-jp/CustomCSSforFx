# usage: prefdiff.py <old Firefox tree> <new Firefox tree>
# Lists prefs whose default value in browser/app/profile/firefox.js changed for
# release builds (and, separately, prefs that only changed inside #ifdef NIGHTLY_BUILD
# or EARLY_BETA_OR_EARLIER blocks). A UI that is switched by a pref keeps its old
# markup and selectors in the source, so the identifier checks cannot see the switch.
import re,sys
import os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from prefdiff_parse import parse,UNRESOLVED
# a pref with no single default (it differs by platform or feature, or sits under a condition
# that cannot be parsed) shows as '(unresolved)', not '(none)', which would read as removed
ar,ae=parse(sys.argv[1]+'/browser/app/profile/firefox.js'); ua=set(UNRESOLVED)
br,be=parse(sys.argv[2]+'/browser/app/profile/firefox.js'); ub=set(UNRESOLVED)
def val(d,u,k,build): return d[k] if k in d else '(unresolved)' if (k,build) in u else '(none)'
def show(title,a,b,build,keep=lambda k:True):
    # keep filters the keys, so that values and unresolved states go through the same test
    # (review, 2026-12-05: a pref whose release default changed was left out of the Nightly
    # values but came back from the unresolved ones, printed as '(unresolved) -> (none)')
    print('##',title)
    for k in sorted(set(a)|set(b)|{k for k,n in ua|ub if n==build}):
        if not keep(k): continue
        x,y=val(a,ua,k,build),val(b,ub,k,build)
        if x!=y: print(f'  {k}: {x} -> {y}')
show('release default changed',ar,br,'release')
# Nightly: only prefs whose release state did not change (or that release does not have)
show('Nightly/early-beta default changed (release unchanged)',ae,be,'nightly',
     lambda k:val(ar,ua,k,'release')==val(br,ub,k,'release') or (k not in br and (k,'release') not in ub))
