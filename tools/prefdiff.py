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
def show(title,a,b,build):
    print('##',title)
    for k in sorted(set(a)|set(b)|{k for k,n in ua^ub if n==build}):
        x,y=val(a,ua,k,build),val(b,ub,k,build)
        if x!=y: print(f'  {k}: {x} -> {y}')
show('release default changed',ar,br,'release')
show('Nightly/early-beta default changed (release unchanged)',{k:v for k,v in ae.items() if ar.get(k)==br.get(k) or k not in br},{k:v for k,v in be.items() if ar.get(k)==br.get(k) or k not in br},'nightly')
