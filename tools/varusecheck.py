# usage: varusecheck.py <old Firefox tree> <new Firefox tree> <CCSS current/>
# Variables that CCSS (re)defines but Firefox stopped reading (var(--x) present in old tree, absent in new).
# Such overrides silently stop having any effect.
import os,re,sys
def uses(root):
    s=set()
    for d,_,fs in os.walk(root):
        for f in fs:
            if f.endswith(('.css','.scss','.mjs','.js','.html','.xhtml','.inc')):
                s.update(re.findall(r'var\(\s*(--[\w-]+)',open(os.path.join(d,f),encoding='utf-8',errors='ignore').read()))
    return s
old,new=uses(sys.argv[1]),uses(sys.argv[2])
ccdef={}
for r,_,fs in os.walk(sys.argv[3]):
    for f in fs:
        if f.endswith('.css'):
            p=os.path.join(r,f); t=re.sub(r'/\*.*?\*/','',open(p,encoding='utf-8',errors='ignore').read(),flags=re.S)
            ccuse=set(re.findall(r'var\(\s*(--[\w-]+)',t))
            for v in re.findall(r'(--[\w-]+)\s*:',t):
                if v not in ccuse: ccdef.setdefault(v,set()).add(os.path.relpath(p,sys.argv[3]).replace(os.sep,"/"))
for v in sorted((old-new)&set(ccdef)):
    print(v, len(ccdef[v]), sorted(ccdef[v])[:6])
