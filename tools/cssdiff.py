# usage: cssdiff.py <old Firefox tree> <new Firefox tree> [<path> ...]
# Semantic diff of Firefox's CSS for reading a step's changes (procedure: ソースの差分を読む).
# Nested rules are flattened (& resolved), then selectors and declarations are
# normalised so that pure reformatting drops out: whitespace, quotes in attribute
# selectors, hex case, leading zeros (.5 -> 0.5), spaces after commas.
# Prints, per file and per selector, the declarations removed (-) and added (+).
# Paths are files or directories relative to the tree roots; default: the main
# chrome theme directories.
import os,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hiddencheck import strip_comments,split
DEFAULT=['browser/themes','toolkit/themes','browser/components','toolkit/content/widgets']
def rules(t,parents=('',),at=''):
    i=0;n=len(t);start=0
    while i<n:
        c=t[i]
        if c=='{':
            head=t[start:i].strip(); depth=1; j=i+1
            while j<n and depth:
                if t[j]=='{': depth+=1
                elif t[j]=='}': depth-=1
                j+=1
            body=t[i+1:j-1]
            if head.startswith('@'):
                if re.match(r'@(media|supports|layer|-moz-document|container)',head):
                    # '@media all' (pref_resolve.py writes it for a condition decided true)
                    # is no condition: its rules compete with unconditional ones; outer
                    # conditions stay (review, 2026-12-05)
                    h=norm_ws(head)
                    sub=at if h.lower()=='@media all' else (at+' '+h).strip()
                    # declarations written straight inside an at-rule nested in a style rule
                    # (#nav-bar { @media ... { display: block } }) belong to the outer
                    # selectors (review, 2026-12-05: they were dropped); the recursive call
                    # yields them in source order
                    yield from rules(body,parents,sub)
                elif head.startswith('@keyframes'): yield (at,norm_ws(head),'(keyframes)')
            else:
                sels=[]
                for p in parents:
                    for s in split(head):
                        s=s.strip()
                        if s: sels.append(s.replace('&',p) if '&' in s else (p+' '+s).strip())
                yield from rules(body,tuple(sels) or parents,at)
            i=j; start=j; continue
        # inside a style rule (parents set), text up to ';' or the end is a declaration of
        # the parents. Declarations and nested rules are yielded in source order, so that
        # winners() sees `display: block` after a nested @media as later (review,
        # 2026-12-05: moving it from before to after the @media changed flex to block
        # and printed nothing, because all declarations of a rule came first)
        if c==';' and parents!=('',):
            yield from _decl(t[start:i],parents,at)
        if c in ';}': start=i+1
        i+=1
    if parents!=('',):
        yield from _decl(t[start:],parents,at)
def _decl(seg,parents,at):
    seg=seg.strip()
    if ':' in seg:
        for s in parents: yield (at,norm_sel(s),norm_decl(seg))
def decls(body):
    """declarations at depth 0; text in front of a nested block is a selector, not a declaration"""
    out=[];cur='';depth=0;i=0
    while i<len(body):
        c=body[i]
        if c=='{':
            depth=1;i+=1
            while i<len(body) and depth:
                if body[i]=='{': depth+=1
                elif body[i]=='}': depth-=1
                i+=1
            cur='';continue
        if c==';':
            if ':' in cur: out.append(cur.strip())
            cur=''
        else: cur+=c
        i+=1
    if ':' in cur and cur.strip(): out.append(cur.strip())
    return out
def norm_ws(s): return re.sub(r'\s+',' ',s).strip()
def norm_sel(s):
    s=norm_ws(s)
    s=re.sub(r'\[([\w-]+)([~|^$*]?=)"([^"]*)"\]',r'[\1\2\3]',s)
    s=re.sub(r'\s*([>+~,])\s*',r' \1 ',s).replace(' , ',', ')
    return norm_ws(s)
def norm_decl(d):
    d=norm_ws(d)
    k,v=d.split(':',1); v=v.strip()
    v=re.sub(r'#[0-9A-Fa-f]{3,8}\b',lambda m:m.group(0).lower(),v)
    v=re.sub(r'(?<![\w.])\.(\d)',r'0.\1',v)
    v=re.sub(r'\s*,\s*',', ',v); v=re.sub(r'\(\s+','(',v); v=re.sub(r'\s+\)',')',v)
    v=v.replace("'",'"')
    return k.strip().lower()+': '+v
def winners(rs):
    # the declaration that wins per (at-rule context, selector, property) within one file:
    # the last one, except that !important beats any plain one. Comparing sets of
    # declarations misses a change of order alone (review, 2026-12-05: swapping two rules
    # for #nav-bar with display: flex and display: block changed the result and printed nothing)
    w={}
    for at,s,d in rs:
        if d=='(keyframes)': continue
        k,v=d.split(': ',1)
        imp='!important' in v.replace(' ','')
        old=w.get((at,s,k))
        if old is None or imp or not old[1]: w[(at,s,k)]=(d,imp)
    return {key:d for key,(d,_) in w.items()}
def collect(root,paths):
    out={}
    for p in paths:
        full=os.path.join(root,p)
        files=[full] if os.path.isfile(full) else [os.path.join(d,f) for d,_,fs in os.walk(full) for f in fs if f.endswith('.css') and not re.search(r'/tests?/',d)]
        for f in files:
            if not os.path.exists(f): continue
            r=os.path.relpath(f,root).replace(os.sep,"/")
            t=strip_comments(open(f,encoding='utf-8',errors='ignore').read())
            out[r]=(list(rules(t)),statements(t))
    return out
def statements(t):
    # @import and @layer in the order they appear (statements, and the names of @layer
    # blocks): their order changes the cascade, which the rule comparison does not see
    # (review, 2026-12-05). Only the order is reported; the cascade is not computed.
    out=[]
    for m in re.finditer(r'@import\b[^;{}]*;|@layer\b[^;{}]*[;{]',t):
        s=norm_ws(m.group(0).rstrip(';{'))
        out.append(s+(' {...}' if m.group(0).endswith('{') else ';'))
    return out
def main():
    a,b=sys.argv[1],sys.argv[2]; paths=sys.argv[3:] or DEFAULT
    A=collect(a,paths); B=collect(b,paths)
    for f in sorted(set(A)|set(B)):
        (la,sa),(lb,sb)=A.get(f,([],[])),B.get(f,([],[]))
        ra=set(la); rb=set(lb); wa=winners(la); wb=winners(lb)
        # winner changed although both declarations are in both versions: order alone
        order=[(key,wa[key],wb[key]) for key in set(wa)&set(wb)
               if wa[key]!=wb[key] and (key[0],key[1],wb[key]) in ra and (key[0],key[1],wa[key]) in rb]
        if ra==rb and not order and sa==sb: continue
        tag=' (new file)' if f not in A else ' (removed file)' if f not in B else ''
        rem=ra-rb; add=rb-ra
        print(f'=== {f}{tag}  -{len(rem)} +{len(add)}'+(f' ~{len(order)}' if order else ''))
        if tag: continue
        if sa!=sb:
            print('  @import / @layer (in order)')
            for s in sa: print('      was '+s)
            for s in sb: print('      now '+s)
        by={}
        for at,s,d in rem: by.setdefault((at,s),[]).append('- '+d)
        for at,s,d in add: by.setdefault((at,s),[]).append('+ '+d)
        for (at,s,_),da,db in order: by.setdefault((at,s),[]).append('~ '+db+'   (was '+da.split(': ',1)[1]+'; order changed)')
        for (at,s),ds in sorted(by.items()):
            print('  '+(f'[{at}] ' if at else '')+s)
            for d in sorted(ds,key=lambda x:(x[2:],x[0])): print('      '+d)
if __name__=='__main__': main()
