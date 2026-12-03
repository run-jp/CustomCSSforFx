# usage: prefdiff.py <old Firefox tree> <new Firefox tree>
# Lists prefs whose default value in browser/app/profile/firefox.js changed for
# release builds (and, separately, prefs that only changed inside #ifdef NIGHTLY_BUILD
# or EARLY_BETA_OR_EARLIER blocks). A UI that is switched by a pref keeps its old
# markup and selectors in the source, so the identifier checks cannot see the switch.
import re,sys
import os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from prefdiff_parse import parse
ar,ae=parse(sys.argv[1]+'/browser/app/profile/firefox.js')
br,be=parse(sys.argv[2]+'/browser/app/profile/firefox.js')
def show(title,a,b):
    print('##',title)
    for k in sorted(set(a)|set(b)):
        if a.get(k)!=b.get(k): print(f'  {k}: {a.get(k,"(none)")} -> {b.get(k,"(none)")}')
show('release default changed',ar,br)
show('Nightly/early-beta default changed (release unchanged)',{k:v for k,v in ae.items() if ar.get(k)==br.get(k) or k not in br},{k:v for k,v in be.items() if ar.get(k)==br.get(k) or k not in br})
