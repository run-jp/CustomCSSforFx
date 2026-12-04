# usage: pref_resolve.py <Firefox tree> <out tree> <pref>=on|off [<pref>=on|off ...]
# Generalised nova_resolve.py: copies the tree and resolves CSS that branches on the
# given boolean prefs, all at once (a condition such as `-moz-pref("a") or -moz-pref("b")`
# is decided from both values):
#  - in an @media condition that has -moz-pref("<pref>"), only that test is replaced by
#    its value and the condition simplified (mediaq.py); the other tests stay. Decided
#    true: kept as `@media all`; decided false: the block is dropped; otherwise kept with
#    the rest of the condition, e.g. -moz-pref("p") or (not (-moz-platform: linux)) with
#    p=off becomes `@media not (-moz-platform: linux)`. A condition mediaq.py cannot parse
#    is kept as it is (printed as "unparsed (kept)").
#  - a file that every @import of it imports under a condition decided false is dropped
#    from the copy (chrome://browser/skin/, chrome://global/skin/ and relative urls).
# Only CSS is resolved; JS that reads the prefs is left as is.
# With --release instead of pref list, every pref used as -moz-pref("name") in the tree
# is resolved to its release default from browser/app/profile/firefox.js (prefs only
# defined elsewhere, e.g. StaticPrefList.yaml, are left unresolved).
# --release can be combined with <pref>=on|off overrides: everything else at its release
# default, the named prefs forced (e.g. --release sidebar.revamp=on).
# Use prefdiff.py to find the prefs whose release default changed in a step.
import os,re,shutil,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mediaq import substitute
src,dst=sys.argv[1],sys.argv[2]
# the output is deleted first: refuse an output that is the input, holds it or lies inside
# it, by real path (review, 2026-12-05: the same path for both went to rmtree)
rs,rd=(os.path.normcase(os.path.realpath(x)) for x in (src,dst))
if rs==rd or rs.startswith(rd.rstrip(os.sep)+os.sep) or rd.startswith(rs.rstrip(os.sep)+os.sep):
    sys.exit('error: output %s is the input tree %s, holds it or lies inside it'%(dst,src))
args=sys.argv[3:]
if '--release' in args:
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
PREFRX=re.compile(r'''-moz-pref\(\s*["']([^"']+)["']\s*\)''')
KNOWN=dict(PREFS)
TESTS={'-moz-pref("%s")'%k:v for k,v in PREFS}
def known_in(cond):
    return any(n in KNOWN for n in PREFRX.findall(cond))
def decide(cond):
    # True / False, or the condition left after replacing every known pref by its value.
    # A condition mediaq.py cannot parse is kept as it is.
    r=substitute(cond,TESTS)
    if isinstance(r,str) and known_in(r):
        print('unparsed (kept):',' '.join(cond.split()))
    return r
def resolve(t):
    out=[];i=0;n=len(t)
    while i<n:
        j=t.find('@media',i)
        if j<0: out.append(t[i:]);break
        k=t.find('{',j)
        if k<0: out.append(t[i:]);break
        cond=t[j+6:k]
        if not known_in(cond) or ';' in cond or '}' in cond:
            out.append(t[i:k+1]); i=k+1; continue
        depth=1;m=k+1
        while m<n and depth:
            if t[m]=='{': depth+=1
            elif t[m]=='}': depth-=1
            m+=1
        out.append(t[i:j])
        r=decide(cond)
        if r is True: out.append('@media all {'+resolve(t[k+1:m-1])+'}')
        elif r is not False: out.append('@media '+r.strip()+' {'+resolve(t[k+1:m-1])+'}')
        i=m
    return ''.join(out)
if os.path.exists(dst): shutil.rmtree(dst)
shutil.copytree(src,dst)
# All prefs at once: resolving one pref after another decided `a or b` from a alone.
# An imported file is dropped only when every @import of it in the tree is decided false:
# one file imported under both `a` and `not a` stays (review, 2026-12-04). Commented-out
# @import lines are not imports.
IMPORT=re.compile(r'''@import\s+(?:url\(\s*["']?([^"')]+)["']?\s*\)|["']([^"']+)["'])\s*([^;]*);''')
COMMENT=re.compile(r'/\*.*?\*/',re.S)
def target(u,here):
    for pre,rep in (('chrome://browser/skin/','browser/themes/shared/'),('chrome://global/skin/','toolkit/themes/shared/')):
        if u.startswith(pre): return os.path.normcase(os.path.normpath(os.path.join(dst,rep+u[len(pre):])))
    if re.match(r'^[a-z][a-z0-9+.-]*:',u,re.I): return None
    return os.path.normcase(os.path.normpath(os.path.join(here,u)))
dead,live={},set()
for d,_,fs in os.walk(dst):
    for f in fs:
        if not f.endswith('.css'): continue
        p=os.path.join(d,f); t=open(p,encoding='utf-8',errors='ignore').read()
        for m in IMPORT.finditer(COMMENT.sub(' ',t)):
            q=target(m.group(1) or m.group(2),d)
            if q is None: continue
            if known_in(m.group(3)) and decide(m.group(3)) is False: dead.setdefault(q,p)
            else: live.add(q)
        if known_in(t): open(p,'w',encoding='utf-8').write(resolve(t))
ROOT=os.path.normcase(os.path.realpath(dst))
def inside(q):
    # only a .css file of the copy itself may be removed: a relative url can point
    # outside it (../../..), and a link inside the copy can lead out of it (review, 2026-12-04)
    r=os.path.normcase(os.path.realpath(q))
    return r.endswith('.css') and os.path.isfile(r) and os.path.commonpath([ROOT,r])==ROOT
for q in sorted(dead):
    if q in live: print('kept (also imported without a false condition)',os.path.relpath(q,dst).replace(os.sep,"/"))
    elif not os.path.exists(q): continue
    elif not inside(q): print('not removed (outside the copy or not a .css file)',q)
    else: os.remove(q); print('dropped',os.path.relpath(q,dst).replace(os.sep,"/"))
