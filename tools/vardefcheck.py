# usage: vardefcheck.py <uidiff out.json> <CCSS current/>
# CCSS var() names whose definition disappeared from Firefox (vardefs_removed), even if the name is still referenced somewhere.
import json,os,re,sys
d=json.load(open(sys.argv[1])); rem=set(d['vardefs_removed'])
ccdef=set(); use={}
for r,_,fs in os.walk(sys.argv[2]):
    for f in fs:
        if not f.endswith('.css'): continue
        p=os.path.join(r,f); t=re.sub(r'/\*.*?\*/','',open(p,encoding='utf-8',errors='ignore').read(),flags=re.S)
        ccdef.update(re.findall(r'(--[\w-]+)\s*:',t))
        for v in re.findall(r'var\((--[\w-]+)',t): use.setdefault(v,set()).add(os.path.relpath(p,sys.argv[2]).replace(os.sep,"/"))
for v in sorted(rem & set(use)):
    print(v, '(also defined in CCSS)' if v in ccdef else '', len(use[v]), sorted(use[v])[:5])
