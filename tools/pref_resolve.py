# usage: pref_resolve.py <Firefox tree> <out tree> <pref>=on|off [<pref>=on|off ...]
# Generalised nova_resolve.py: copies the tree and resolves CSS that branches on the
# given boolean prefs, one pref after another:
#  - @media blocks whose condition has -moz-pref("<pref>") are kept (condition replaced
#    by `all`) when the polarity matches, dropped otherwise ("not -moz-pref(...)" = off).
#    Other conditions in the same query are ignored.
#  - @import ... -moz-pref("<pref>") with the wrong polarity drops the imported
#    chrome://browser/skin/ or chrome://global/skin/ file from the copy.
# Only CSS is resolved; JS that reads the prefs is left as is.
# With --release instead of pref list, every pref used as -moz-pref("name") in the tree
# is resolved to its release default from browser/app/profile/firefox.js (prefs only
# defined elsewhere, e.g. StaticPrefList.yaml, are left unresolved).
# --release can be combined with <pref>=on|off overrides: everything else at its release
# default, the named prefs forced (e.g. --release sidebar.revamp=on).
# Use prefdiff.py to find the prefs whose release default changed in a step.
import os,re,shutil,sys
src,dst=sys.argv[1],sys.argv[2]
args=sys.argv[3:]
if '--release' in args:
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
    rel,_=__import__('prefdiff_parse').parse(os.path.join(src,'browser/app/profile/firefox.js'))
    names=set()
    for d,_,fs in os.walk(src):
        for f in fs:
            if f.endswith('.css'):
                names|=set(re.findall(r'-moz-pref\("([^"$]+)"\)',open(os.path.join(d,f),encoding='utf-8',errors='ignore').read()))
    PREFS=sorted((k,rel[k].split(',')[0].strip()=='true') for k in names if k in rel and rel[k].split(',')[0].strip() in ('true','false'))
    over=dict((a.split('=')[0],a.split('=')[1]=='on') for a in args if a!='--release')
    PREFS=[(k,over.pop(k,v)) for k,v in PREFS]+sorted(over.items())
    print('resolving',len(PREFS),'prefs:',' '.join(k+('=on' if v else '=off') for k,v in PREFS))
else:
    PREFS=[(a.split('=')[0],a.split('=')[1]=='on') for a in args]
def polarity(cond,PREF):
    return not re.search(r'\bnot\s+'+re.escape(PREF),cond)
def resolve(t,PREF,ON):
    out=[];i=0;n=len(t)
    while i<n:
        j=t.find('@media',i)
        if j<0: out.append(t[i:]);break
        k=t.find('{',j)
        if k<0: out.append(t[i:]);break
        cond=t[j+6:k]
        if PREF not in cond or ';' in cond or '}' in cond:
            out.append(t[i:k+1]); i=k+1; continue
        depth=1;m=k+1
        while m<n and depth:
            if t[m]=='{': depth+=1
            elif t[m]=='}': depth-=1
            m+=1
        out.append(t[i:j])
        if polarity(cond,PREF)==ON: out.append('@media all {'+resolve(t[k+1:m-1],PREF,ON)+'}')
        i=m
    return ''.join(out)
if os.path.exists(dst): shutil.rmtree(dst)
shutil.copytree(src,dst)
for name,ON in PREFS:
    PREF='-moz-pref("%s")'%name
    drop=set()
    for d,_,fs in os.walk(dst):
        for f in fs:
            if not f.endswith('.css'): continue
            p=os.path.join(d,f); t=open(p,encoding='utf-8',errors='ignore').read()
            if PREF not in t: continue
            for m in re.finditer(r'@import\s+url\(["\']?([^"\')]+)["\']?\)\s*([^;]*);',t):
                if PREF in m.group(2) and polarity(m.group(2),PREF)!=ON:
                    u=m.group(1)
                    for pre,rep in (('chrome://browser/skin/','browser/themes/shared/'),('chrome://global/skin/','toolkit/themes/shared/')):
                        if u.startswith(pre): drop.add(os.path.join(dst,rep+u[len(pre):]))
            open(p,'w',encoding='utf-8').write(resolve(t,PREF,ON))
    for p in drop:
        if os.path.exists(p): os.remove(p); print('dropped',os.path.relpath(p,dst).replace(os.sep,"/"))
