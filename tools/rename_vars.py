# usage: rename_vars.py <map file: "old new" per line> <CCSS current/>
# Renames CSS custom properties (definitions and var() uses) as whole tokens.
import os,re,sys
pairs=[l.split() for l in open(sys.argv[1]) if l.strip() and not l.startswith('#')]
pairs.sort(key=lambda p:-len(p[0]))
rx=re.compile('(?<![\\w-])('+'|'.join(re.escape(o) for o,_ in pairs)+')(?![\\w-])')
m=dict(pairs); n=0
for d,_,fs in os.walk(sys.argv[2]):
    for f in fs:
        if f.endswith('.css'):
            p=os.path.join(d,f); t=open(p,encoding='utf-8').read()
            t2,k=rx.subn(lambda x:m[x.group(1)],t)
            if k: open(p,'w',encoding='utf-8').write(t2); n+=k
print('renamed',n)
