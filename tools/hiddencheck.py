# usage: hiddencheck.py <old Firefox tree> <new Firefox tree> <CCSS current/>
# Lists ids/classes that Firefox's own CSS newly hides unconditionally
# (display: none on a selector whose last compound is just #id or .class),
# and which CCSS styles. An element can stay in the markup while Firefox stops
# showing it, e.g. the old #searchbar when browser.search.widget.new became the
# default (Fx149) or #tracking-protection-icon-container under the trust panel.
# Run it on pref-resolved trees (pref_resolve.py) so that @media -moz-pref()
# blocks count only when the pref is on.
import os,re,sys
def strip_comments(t): return re.sub(r'/\*.*?\*/','',t,flags=re.S)
def rules(t,parents=('',)):
    i=0;n=len(t);sel_start=0
    while i<n:
        c=t[i]
        if c=='{':
            head=t[sel_start:i].strip(); depth=1; j=i+1
            while j<n and depth:
                if t[j]=='{': depth+=1
                elif t[j]=='}': depth-=1
                j+=1
            body=t[i+1:j-1]
            if head.startswith('@'):
                # @media -moz-pref() blocks left unresolved by pref_resolve.py are skipped:
                # their pref is not in firefox.js, so we cannot tell whether they apply.
                if '-moz-pref(' in head or 'display-mode' in head: pass
                elif re.match(r'@(media|supports|layer|-moz-document|container)',head):
                    # declarations written straight inside an at-rule nested in a style rule
                    # (#nav-bar { @media ... { display: none } }) belong to the outer
                    # selectors (review, 2026-12-05: they were dropped)
                    if parents!=('',):
                        d=';'.join(top_decls(body))
                        if d: yield list(parents),d
                    yield from rules(body,parents)
            else:
                sels=[]
                for p in parents:
                    for s in split(head):
                        s=s.strip()
                        if not s: continue
                        sels.append(s.replace('&',p) if '&' in s else (p+' '+s).strip())
                decl=';'.join(top_decls(body))
                yield sels,decl
                yield from rules(body,tuple(sels) or parents)
            i=j; sel_start=j; continue
        if c==';' : sel_start=i+1
        if c=='}': sel_start=i+1
        i+=1
def top_decls(body):
    # declarations at depth 0 only; text in front of a nested block is a selector
    out=[];cur='';i=0;n=len(body)
    while i<n:
        c=body[i]
        if c=='{':
            depth=1;i+=1
            while i<n and depth:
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
def split(s):
    out=[];d=0;cur=''
    for ch in s:
        if ch in '([': d+=1
        elif ch in ')]': d-=1
        if ch==',' and d==0: out.append(cur); cur=''
        else: cur+=ch
    out.append(cur); return out
def hidden(root):
    res={}
    for d,_,fs in os.walk(root):
        for f in fs:
            if not f.endswith('.css'): continue
            p=os.path.join(d,f)
            t=strip_comments(open(p,encoding='utf-8',errors='ignore').read())
            for sels,decl in rules(t):
                if not re.search(r'(^|;|\s)display\s*:\s*none\b',decl): continue
                for s in sels:
                    last=re.split(r'[\s>+~]+',s.strip())[-1]
                    if re.fullmatch(r'[#.][\w-]+',last): res.setdefault(last,set()).add(os.path.relpath(p,root).replace(os.sep,"/")+': '+re.sub(r'\s+',' ',s.strip())[:120])
    return res
if __name__=='__main__':
    a=hidden(sys.argv[1]); b=hidden(sys.argv[2])
    used={}
    for d,_,fs in os.walk(sys.argv[3]):
        for f in fs:
            if f.endswith('.css'):
                p=os.path.join(d,f); t=strip_comments(open(p,encoding='utf-8',errors='ignore').read())
                for m in set(re.findall(r'[#.][A-Za-z_][\w-]*',t)): used.setdefault(m,set()).add(os.path.relpath(p,sys.argv[3]).replace(os.sep,"/"))
    for k in sorted(set(b)-set(a)):
        if k in used:
            u=sorted(used[k]); print(k,len(u),u[:4]); [print('    hidden by',x) for x in sorted(b[k])[:3]]
