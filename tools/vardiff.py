# usage: vardiff.py <tree A> <tree B> <CCSS current/>
# For CSS variables that CCSS reads or overrides, list those whose set of definitions
# (value text, whitespace-normalised) differs between two Firefox trees.
import os,re,sys
def defs(root):
    m={}
    for d,_,fs in os.walk(root):
        for f in fs:
            if f.endswith('.css'):
                t=re.sub(r'/\*.*?\*/','',open(os.path.join(d,f),encoding='utf-8',errors='ignore').read(),flags=re.S)
                for k,v in re.findall(r'(--[\w-]+)\s*:\s*([^;{}]+)',t):
                    m.setdefault(k,set()).add(' '.join(v.split()))
    return m
A,B=defs(sys.argv[1]),defs(sys.argv[2])
cc={}
for d,_,fs in os.walk(sys.argv[3]):
    for f in fs:
        if f.endswith('.css'):
            t=open(os.path.join(d,f),encoding='utf-8',errors='ignore').read()
            for v in set(re.findall(r'var\(\s*(--[\w-]+)',t))|set(re.findall(r'(--[\w-]+)\s*:',t)):
                cc.setdefault(v,set()).add(f)
for v in sorted(cc):
    a,b=A.get(v,set()),B.get(v,set())
    if a!=b and (a or b):
        print('%s  [%d CCSS files]\n   - %s\n   + %s'%(v,len(cc[v]),' | '.join(sorted(a-b))[:300],' | '.join(sorted(b-a))[:300]))
