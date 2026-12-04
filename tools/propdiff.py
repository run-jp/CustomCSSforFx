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
from cssdiff import rules as cssrules,winners,norm_decl
PROPS=sys.argv[4].split(',') if len(sys.argv)>4 else ['position','overflow','overflow-x','overflow-y','display','contain','box-sizing']
def collect(root):
    # res: #id/.class -> set of (property, value); win: #id/.class -> {(file, selector,
    # property): the value that wins in that file}. The set alone misses a change of order
    # (review, 2026-12-05: swapping display: flex and display: block for #nav-bar printed nothing)
    res={}; win={}
    for d,_,fs in os.walk(root):
        for f in fs:
            if not f.endswith('.css'): continue
            p=os.path.join(d,f); t=strip_comments(open(p,encoding='utf-8',errors='ignore').read())
            rel=os.path.relpath(p,root).replace(os.sep,'/')
            for sels,decl in rules(t):
                pv=[]
                for m in re.finditer(r'(?:^|;)\s*([\w-]+)\s*:\s*([^;]+)',decl):
                    if m.group(1) in PROPS: pv.append((m.group(1),re.sub(r'\s+',' ',m.group(2).strip())))
                if not pv: continue
                for s in sels:
                    last=lastpart(s)
                    if last:
                        for x in pv: res.setdefault(last,set()).add(x)
            # winners per (file, @media/@supports context, selector, property), with cssdiff.py's
            # parser, which keeps the context: without it, swapping a screen and a print block
            # read as an order change, and a change inside screen was hidden by a later print
            # block (review, 2026-12-05). Unresolved -moz-pref() blocks are left out as in rules().
            for (at,s,k),dv in winners(cssrules(t)).items():
                if k not in PROPS or '-moz-pref(' in at or 'display-mode' in at: continue
                last=lastpart(s)
                if last: win.setdefault(last,{})[(rel,at,s,k)]=dv.split(': ',1)[1]
    return res,win
def lastpart(s):
    last=re.split(r'[\s>+~]+',s.strip())[-1]
    return last if re.fullmatch(r'[#.][\w-]+',last) else None
def nv(p,v): return norm_decl(p+': '+v).split(': ',1)[1]
if __name__=='__main__':
    (a,wa),(b,wb)=collect(sys.argv[1]),collect(sys.argv[2])
    used={}
    for d,_,fs in os.walk(sys.argv[3]):
        for f in fs:
            if f.endswith('.css'):
                p=os.path.join(d,f); t=strip_comments(open(p,encoding='utf-8',errors='ignore').read())
                for m in set(re.findall(r'[#.][A-Za-z_][\w-]*',t)): used.setdefault(m,set()).add(os.path.relpath(p,sys.argv[3]).replace(os.sep,"/"))
    for k in sorted(set(a)|set(b)):
        if k not in used or k not in a or k not in b: continue  # vanished/new identifiers are uidiff's job
        add_s=b[k]-a[k]; rem_s=a[k]-b[k]; add=sorted(add_s); rem=sorted(rem_s)
        # the winning value of a selector changed and the -/+ lines do not show it (both values
        # are still there, in another order or under another selector of the same #id/.class)
        x,y=wa.get(k,{}),wb.get(k,{})
        na={(p,nv(p,v)) for p,v in add_s}; nr={(p,nv(p,v)) for p,v in rem_s}
        order=sorted((key,x[key],y[key]) for key in set(x)&set(y)
                     if x[key]!=y[key] and (key[3],y[key]) not in na and (key[3],x[key]) not in nr)
        if not add and not rem and not order: continue
        print(k,len(used[k]),sorted(used[k])[:3])
        for v in rem: print('   -',v[0]+':',v[1])
        for v in add: print('   +',v[0]+':',v[1])
        for (f,at,s,p),va,vb in order: print('   ~',f'{p}: {vb}   (was {va}; order changed, {s}'+(f' [{at}]' if at else '')+f' in {f})')
