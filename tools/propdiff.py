# usage: propdiff.py <old Firefox tree> <new Firefox tree> <CCSS current/> [props]
# For ids/classes that CCSS uses, lists Firefox rules whose layout-defining
# declarations changed: the selector's last compound is just that #id/.class and
# the (property, value) set for the given properties differs between the trees.
# Default properties: position, overflow(-x/-y), display, contain, box-sizing.
# Catches layout changes that keep every selector valid, e.g. Fx157 making
# .urlbarView-row a containing block (position: relative) inside a scrolling list,
# which broke modules that absolutely position .urlbarView-url/-title.
# Run on pref-resolved trees (pref_resolve.py --release).
import os,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hiddencheck import rules,strip_comments
PROPS=sys.argv[4].split(',') if len(sys.argv)>4 else ['position','overflow','overflow-x','overflow-y','display','contain','box-sizing']
def collect(root):
    res={}
    for d,_,fs in os.walk(root):
        for f in fs:
            if not f.endswith('.css'): continue
            p=os.path.join(d,f); t=strip_comments(open(p,encoding='utf-8',errors='ignore').read())
            for sels,decl in rules(t):
                pv=set()
                for m in re.finditer(r'(?:^|;)\s*([\w-]+)\s*:\s*([^;]+)',decl):
                    if m.group(1) in PROPS: pv.add((m.group(1),re.sub(r'\s+',' ',m.group(2).strip())))
                if not pv: continue
                for s in sels:
                    last=re.split(r'[\s>+~]+',s.strip())[-1]
                    if re.fullmatch(r'[#.][\w-]+',last):
                        for x in pv: res.setdefault(last,set()).add(x)
    return res
if __name__=='__main__':
    a=collect(sys.argv[1]); b=collect(sys.argv[2])
    used={}
    for d,_,fs in os.walk(sys.argv[3]):
        for f in fs:
            if f.endswith('.css'):
                p=os.path.join(d,f); t=strip_comments(open(p,encoding='utf-8',errors='ignore').read())
                for m in set(re.findall(r'[#.][A-Za-z_][\w-]*',t)): used.setdefault(m,set()).add(os.path.relpath(p,sys.argv[3]).replace(os.sep,"/"))
    for k in sorted(set(a)|set(b)):
        if k not in used or a.get(k,set())==b.get(k,set()): continue
        if k not in a or k not in b: continue  # vanished/new identifiers are uidiff's job
        add=sorted(b[k]-a[k]); rem=sorted(a[k]-b[k])
        print(k,len(used[k]),sorted(used[k])[:3])
        for x in rem: print('   -',x[0]+':',x[1])
        for x in add: print('   +',x[0]+':',x[1])
