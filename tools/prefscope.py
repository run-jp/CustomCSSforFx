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
from mediaq import substitute
EXT=('.css','.js','.mjs','.xhtml','.inc','.html','.xml','.ftl')
WIN=40
IDENT=re.compile(r'([#.])(-?[A-Za-z_][\w-]*)')
def blocks(t,pref):
    """yield (on?, body) for @media blocks that apply with the pref on (True) and with it off
    (False). A block that applies either way through another condition counts on both
    sides (it still branches on the pref); one that never applies is left out. See sides()."""
    for side,body,_ in sides(t,pref):
        if side in ('on','both'): yield True,body
        if side in ('off','both'): yield False,body
def sides(t,pref):
    """yield (side, body, note) for @media blocks whose condition mentions -moz-pref("pref").
    The condition is evaluated with mediaq.py for pref on and for pref off (review,
    2026-12-05: 'not ((prefers-contrast) or -moz-pref(...))' was put on the on side because
    only a 'not' right in front of the pref was looked at). side: 'on' / 'off' (applies only
    then), 'both' (applies either way, through another condition), 'never'; note: what the
    block still depends on, e.g. 'off: not (prefers-contrast)'. A condition mediaq.py cannot
    parse falls back to the old rule (a 'not' in front of the pref) with note 'unparsed'."""
    # A nested @media applies only when every condition around it holds: the conditions of
    # the chain are evaluated one by one and combined with 'and' (review, 2026-12-05: a rule
    # in '-moz-pref(x)' inside 'not -moz-pref(x)' applies never, and was put on the off side).
    # Each block is credited with its own rules only, not those of the @media inside it.
    key='-moz-pref("%s")'%pref
    for chain,body in raw_blocks(t,key):
        r={}
        for v in (True,False):
            parts=[substitute(c,{key:v}) for c in chain]
            r[v]=False if any(x is False for x in parts) else ' and '.join(x for x in parts if isinstance(x,str)) or True
        if any(isinstance(x,str) and key in x for x in r.values()):
            inner=[c for c in chain if key in c][-1]
            yield ('off' if re.search(r'\bnot\s+'+re.escape(key),inner) else 'on'),body,'unparsed: '+' / '.join(c.strip() for c in chain)
            continue
        note='; '.join('%s: %s'%('on' if v else 'off',x) for v,x in r.items() if isinstance(x,str))
        side={(True,True):'both',(True,False):'on',(False,True):'off',(False,False):'never'}[(r[True] is not False,r[False] is not False)]
        yield side,body,note
def raw_blocks(t,key,chain=()):
    """yield (conditions from the outermost @media in, own body) for every @media block whose
    chain of conditions mentions key; the own body has the @media blocks inside it removed"""
    for head,body in top_blocks(t):
        if head.startswith('@media'):
            ch=chain+(head[6:],)
            if any(key in c for c in ch): yield ch,without_media(body)
            yield from raw_blocks(body,key,ch)
        else:
            yield from raw_blocks(body,key,chain)
def top_blocks(t):
    """(head, body) of each {...} block at the top level of t, in order"""
    i=0;n=len(t);start=0
    while i<n:
        c=t[i]
        if c=='{':
            depth=1;j=i+1
            while j<n and depth:
                if t[j]=='{': depth+=1
                elif t[j]=='}': depth-=1
                j+=1
            yield t[start:i].strip(),t[i+1:j-1]
            i=j;start=j;continue
        if c in ';}': start=i+1
        i+=1
def without_media(t):
    out=[];i=0;n=len(t);start=0;last=0
    while i<n:
        c=t[i]
        if c=='{':
            depth=1;j=i+1
            while j<n and depth:
                if t[j]=='{': depth+=1
                elif t[j]=='}': depth-=1
                j+=1
            head=t[start:i]
            if head.strip().startswith('@media'): out.append(t[last:start])
            else: out.append(t[last:i+1]+without_media(t[i+1:j-1])+'}')
            last=j;i=j;start=j;continue
        if c in ';}': start=i+1
        i+=1
    out.append(t[last:])
    return ''.join(out)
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
        ids={'on':set(),'off':set(),'both':set(),'never':set()}; notes=[]
        for r in hit:
            if r.endswith('.css'):
                for side,body,note in sides(strip_comments(files[r]),pref):
                    ids[side]|=selectors(body)
                    if note: notes.append('%s (%s): %s'%(r,side,note))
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
        for label,s in (('CSS, pref on',ids['on']),('CSS, pref off',ids['off']),
                        ('CSS, either way (another condition decides)',ids['both']),('JS in those files',js)):
            used=sorted(x for x in s if x in use)
            print('## %s: %d identifiers, %d used by CCSS'%(label,len(s),len(used)))
            for x in used: print('   %-45s %s'%(x,' '.join(sorted(use[x])[:4])+(' …+%d'%(len(use[x])-4) if len(use[x])>4 else '')))
        if notes:
            # blocks that also depend on another condition: read these before removing old-UI rules
            print('## blocks that depend on another condition too (%d)'%len(notes))
            for n in notes: print('  ',n)
        new=sorted(x for x in ids['on']|js if x not in use and not x.startswith('<'))
        print('## identifiers only on the pref-on side or in its JS that CCSS does not use (%d):'%len(new))
        print('  ',' '.join(new[:120])+(' …' if len(new)>120 else ''))
        print()
if __name__=='__main__': main()
