# usage: cssdiff.py <old Firefox tree> <new Firefox tree> [<path> ...]
# Semantic diff of Firefox's CSS for reading a step's changes (procedure 3.3).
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
                    yield from rules(body,parents,(at+' '+norm_ws(head)).strip())
                elif head.startswith('@keyframes'): yield (at,norm_ws(head),'(keyframes)')
            else:
                sels=[]
                for p in parents:
                    for s in split(head):
                        s=s.strip()
                        if s: sels.append(s.replace('&',p) if '&' in s else (p+' '+s).strip())
                for d in decls(body):
                    for s in sels: yield (at,norm_sel(s),norm_decl(d))
                yield from rules(body,tuple(sels) or parents,at)
            i=j; start=j; continue
        if c in ';}': start=i+1
        i+=1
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
def collect(root,paths):
    out={}
    for p in paths:
        full=os.path.join(root,p)
        files=[full] if os.path.isfile(full) else [os.path.join(d,f) for d,_,fs in os.walk(full) for f in fs if f.endswith('.css') and not re.search(r'/tests?/',d)]
        for f in files:
            if not os.path.exists(f): continue
            r=os.path.relpath(f,root).replace(os.sep,"/")
            out[r]=set(rules(strip_comments(open(f,encoding='utf-8',errors='ignore').read())))
    return out
def main():
    a,b=sys.argv[1],sys.argv[2]; paths=sys.argv[3:] or DEFAULT
    A=collect(a,paths); B=collect(b,paths)
    for f in sorted(set(A)|set(B)):
        ra=A.get(f,set()); rb=B.get(f,set())
        if ra==rb: continue
        tag=' (new file)' if f not in A else ' (removed file)' if f not in B else ''
        rem=ra-rb; add=rb-ra
        print(f'=== {f}{tag}  -{len(rem)} +{len(add)}')
        if tag: continue
        by={}
        for at,s,d in rem: by.setdefault((at,s),[]).append('- '+d)
        for at,s,d in add: by.setdefault((at,s),[]).append('+ '+d)
        for (at,s),ds in sorted(by.items()):
            print('  '+(f'[{at}] ' if at else '')+s)
            for d in sorted(ds,key=lambda x:(x[2:],x[0])): print('      '+d)
if __name__=='__main__': main()
