# usage: prefscope.py <Firefox tree> <CCSS current/> <pref> [<pref> ...]
# For each UI pref (one that switches between an old and a new UI), shows where the
# switch lives and which CCSS rules sit on the parts it touches:
#  - files that mention the pref (CSS, JS/MJS, XHTML/INC/HTML)
#  - #ids and .classes in CSS @media -moz-pref("<pref>") blocks, split by
#    "on" (block applies when the pref is true) and "off" (not -moz-pref(...))
#  - ids that JS files mentioning the pref look up, hide or create
#    (getElementById, querySelector(All), createElement of custom elements), within
#    40 lines of a mention of the pref
#  (CCSS legacy/ folders are skipped)
#  - the CCSS files that use any of those identifiers
# Use it at three points: when a pref first appears or its Nightly default flips
# (write additive rules for the new UI), when its release default flips (check),
# and when the old branch is removed (clean up rules that only match the old UI).
# The output is a reading list, not a verdict.
import os,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hiddencheck import strip_comments,split
EXT=('.css','.js','.mjs','.xhtml','.inc','.html','.xml','.ftl')
WIN=40
IDENT=re.compile(r'([#.])(-?[A-Za-z_][\w-]*)')
def blocks(t,pref):
    """yield (on?, body) for @media blocks whose condition mentions -moz-pref("pref")."""
    key='-moz-pref("%s")'%pref; i=0
    while True:
        j=t.find('@media',i)
        if j<0: return
        k=t.find('{',j)
        if k<0: return
        cond=t[j+6:k]
        if key not in cond or ';' in cond or '}' in cond: i=k+1; continue
        depth=1;m=k+1
        while m<len(t) and depth:
            if t[m]=='{': depth+=1
            elif t[m]=='}': depth-=1
            m+=1
        yield (not re.search(r'\bnot\s+'+re.escape(key),cond)), t[k+1:m-1]
        i=m
def selectors(body):
    out=set()
    for head in re.findall(r'([^{};]+)\{',body):
        if head.strip().startswith('@'): continue
        for s in split(head):
            for kind,name in IDENT.findall(re.sub(r'\([^()]*\)|\[[^\]]*\]|"[^"]*"','',s)):
                if not re.fullmatch(r'\d.*',name): out.add(kind+name)
    return out
def ccss_idents(root):
    use={}
    for d,_,fs in os.walk(root):
        if '/.git' in d or '/legacy' in d: continue
        for f in fs:
            if not f.endswith('.css'): continue
            p=os.path.join(d,f)
            t=strip_comments(open(p,encoding='utf-8',errors='ignore').read())
            for head in re.findall(r'([^{};]+)\{',t):
                if head.strip().startswith('@'): continue
                for kind,name in IDENT.findall(re.sub(r'\[[^\]]*\]|"[^"]*"','',head)):
                    use.setdefault(kind+name,set()).add(os.path.relpath(p,root).replace(os.sep,"/"))
    return use
def main():
    tree,ccss,prefs=sys.argv[1],sys.argv[2],sys.argv[3:]
    use=ccss_idents(ccss)
    files={}
    for d,_,fs in os.walk(tree):
        if re.search(r'/tests?(/|$)',d): continue
        for f in fs:
            if f.endswith(EXT):
                p=os.path.join(d,f); files[os.path.relpath(p,tree).replace(os.sep,"/")]=open(p,encoding='utf-8',errors='ignore').read()
    for pref in prefs:
        print('#',pref)
        hit=sorted(r for r,t in files.items() if pref in t)
        print('## files mentioning it (%d)'%len(hit))
        for r in hit: print('  ',r)
        ids={True:set(),False:set()}
        for r in hit:
            if r.endswith('.css'):
                for on,body in blocks(strip_comments(files[r]),pref): ids[on]|=selectors(body)
        js=set()
        for r in hit:
            if r.endswith(('.js','.mjs')):
                # only code near a mention of the pref (big files like browser.js read many prefs)
                L=files[r].split('\n'); near=set()
                for n,l in enumerate(L):
                    if pref in l: near|=set(range(max(0,n-WIN),n+WIN))
                t='\n'.join(L[n] for n in sorted(near) if n<len(L))
                js|={'#'+x for x in re.findall(r'getElementById\(\s*["\']([\w-]+)["\']',t)}
                for q in re.findall(r'querySelector(?:All)?\(\s*["\']([^"\']+)["\']',t):
                    js|={k+n for k,n in IDENT.findall(q)}
                js|={'<'+x+'>' for x in re.findall(r'createElement\(\s*["\']([a-z]+-[\w-]+)["\']',t)}
        for label,s in (('CSS, pref on',ids[True]),('CSS, pref off',ids[False]),('JS in those files',js)):
            used=sorted(x for x in s if x in use)
            print('## %s: %d identifiers, %d used by CCSS'%(label,len(s),len(used)))
            for x in used: print('   %-45s %s'%(x,' '.join(sorted(use[x])[:4])+(' …+%d'%(len(use[x])-4) if len(use[x])>4 else '')))
        new=sorted(x for x in ids[True]|js if x not in use and not x.startswith('<'))
        print('## identifiers only on the pref-on side or in its JS that CCSS does not use (%d):'%len(new))
        print('  ',' '.join(new[:120])+(' …' if len(new)>120 else ''))
        print()
if __name__=='__main__': main()
