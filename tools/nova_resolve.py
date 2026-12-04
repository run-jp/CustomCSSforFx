# usage: nova_resolve.py <Firefox tree> <out tree> on|off
# Copies the tree, resolving CSS that depends on the browser.nova.enabled pref:
#  - @media blocks whose condition has -moz-pref("browser.nova.enabled") are kept
#    (condition replaced by `all`) when the polarity matches, dropped otherwise
#    ("not -moz-pref(...)" = Nova off). Other conditions in the same query are ignored.
#  - @import ... -moz-pref("browser.nova.enabled") with the wrong polarity drops the
#    imported chrome://browser/skin/ or chrome://global/skin/ file from the copy.
# Only CSS is resolved; JS that reads the pref is left as is.
import os,re,shutil,sys
src,dst,mode=sys.argv[1],sys.argv[2],sys.argv[3]
ON=mode=='on'
PREF='-moz-pref("browser.nova.enabled")'
def polarity(cond):
    return not re.search(r'\bnot\s+'+re.escape(PREF),cond)
def resolve(t):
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
        if polarity(cond)==ON: out.append('@media all {'+resolve(t[k+1:m-1])+'}')
        i=m
    return ''.join(out)
drop=set()
if os.path.exists(dst): shutil.rmtree(dst)
shutil.copytree(src,dst)
for d,_,fs in os.walk(dst):
    for f in fs:
        if not f.endswith('.css'): continue
        p=os.path.join(d,f); t=open(p,encoding='utf-8',errors='ignore').read()
        if PREF not in t: continue
        for m in re.finditer(r'@import\s+url\(["\']?([^"\')]+)["\']?\)\s*([^;]*);',t):
            if PREF in m.group(2) and polarity(m.group(2))!=ON:
                u=m.group(1)
                for pre,rep in (('chrome://browser/skin/','browser/themes/shared/'),('chrome://global/skin/','toolkit/themes/shared/')):
                    if u.startswith(pre): drop.add(os.path.join(dst,rep+u[len(pre):]))
        open(p,'w',encoding='utf-8').write(resolve(t))
for p in drop:
    if os.path.exists(p): os.remove(p); print('dropped',os.path.relpath(p,dst).replace(os.sep,"/"))
