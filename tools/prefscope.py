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
from mediaq import substitute,pref_names
EXT=('.css','.js','.mjs','.xhtml','.inc','.html','.xml','.ftl')
WIN=40
IDENT=re.compile(r'([#.])(-?[A-Za-z_][\w-]*)')
def blocks(t,pref):
    """yield (on?, identifiers) for @media blocks that apply with the pref on (True) and with
    it off (False). A block that applies either way through another condition counts on both
    sides (it still branches on the pref); one that never applies, or holds no declaration,
    is left out. See sides()."""
    for side,ids,_ in sides(t,pref):
        if side in ('on','both'): yield True,ids
        if side in ('off','both'): yield False,ids
def sides(t,pref):
    """yield (side, identifiers, note) for each @media block whose conditions, with the ones
    around it, mention -moz-pref("pref") and that holds at least one declaration.
    The conditions are evaluated with mediaq.py for pref on and for pref off (review,
    2026-12-05: 'not ((prefers-contrast) or -moz-pref(...))' was put on the on side because
    only a 'not' right in front of the pref was looked at). side: 'on' / 'off' (applies only
    then), 'both' (applies either way, through another condition), 'never'; note: what the
    block still depends on, e.g. 'off: not (prefers-contrast)'. A condition mediaq.py cannot
    parse falls back to the old rule (a 'not' in front of the pref) with note 'unparsed'.
    identifiers: the #ids and .classes of the selectors its declarations apply to."""
    # A nested @media applies only when every condition around it holds: the conditions of
    # the chain are evaluated one by one and combined with 'and' (review, 2026-12-05: a rule
    # in '-moz-pref(x)' inside 'not -moz-pref(x)' applies never, and was put on the off side).
    # The selectors come from where the declarations are, with the outer style rules carried
    # down (CSS nesting): '#nav-bar { @media -moz-pref(x) { display: block } }' is #nav-bar
    # on the on side, and a style rule with no declaration of its own counts for nothing
    # (review, 2026-12-05).
    key='-moz-pref("%s")'%pref
    found={}
    for mid,chain,sels in rule_entries(t):
        if mid is None or not any(pref in pref_names(c) for c in chain): continue
        found.setdefault(mid,(chain,set()))[1].update(sels)
    for mid,(chain,sels) in found.items():
        ids=idents(sels)
        r={}
        for v in (True,False):
            parts=[substitute(c,{key:v}) for c in chain]
            r[v]=False if any(x is False for x in parts) else ' and '.join(x for x in parts if isinstance(x,str)) or True
        if any(isinstance(x,str) and pref in pref_names(x) for x in r.values()):
            inner=[c for c in chain if pref in pref_names(c)][-1]
            yield ('off' if re.search(r'''\bnot\s+-moz-pref\(\s*["']'''+re.escape(pref),inner) else 'on'),ids,'unparsed: '+' / '.join(c.strip() for c in chain)
            continue
        note='; '.join('%s: %s'%('on' if v else 'off',x) for v,x in r.items() if isinstance(x,str))
        side={(True,True):'both',(True,False):'on',(False,True):'off',(False,False):'never'}[(r[True] is not False,r[False] is not False)]
        yield side,ids,note
SKIP_AT=('@keyframes','@-moz-keyframes','@font-face','@property','@counter-style','@page','@font-feature-values')
def rule_entries(t,parents=('',),chain=(),mid=None,counter=None):
    """yield (id of the innermost @media, @media conditions from the outermost in, selectors)
    for every place that holds declarations, with nesting resolved ('&' or a descendant of
    the outer selectors)"""
    if counter is None: counter=[0]
    if parents!=('',) and decls(t): yield mid,chain,parents
    for head,body in top_blocks(t):
        if head.startswith('@media'):
            counter[0]+=1
            yield from rule_entries(body,parents,chain+(head[6:],),counter[0],counter)
        elif head.startswith(SKIP_AT): continue
        elif head.startswith('@'):
            yield from rule_entries(body,parents,chain,mid,counter)
        else:
            sels=[]
            for p in parents:
                for s in split(head):
                    s=s.strip()
                    if s: sels.append(s.replace('&',p) if '&' in s else (p+' '+s).strip())
            yield from rule_entries(body,tuple(sels) or parents,chain,mid,counter)
def decls(body):
    """the declarations of body itself, outside the blocks nested in it"""
    out=[];cur='';depth=0
    for c in body:
        if c=='{': depth+=1; cur=''; continue
        if c=='}': depth-=1; cur=''; continue
        if depth: continue
        if c==';':
            if ':' in cur: out.append(cur.strip())
            cur=''
        else: cur+=c
    if ':' in cur and cur.strip(): out.append(cur.strip())
    return out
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
# functional pseudo-classes whose argument is a selector list: their #ids and .classes count
# (review, 2026-12-05: ':is(#nav-bar, .panel)' gave no identifier, as every (...) was dropped)
SEL_FUNCS=('is','where','not','has','matches','-moz-any','host','host-context','slotted')
INNER=re.compile(r'([\w-]*)\(([^()]*)\)')
def unwrap(s):
    s=re.sub(r'\[[^\]]*\]|"[^"]*"|\'[^\']*\'','',s)
    while True:
        n=INNER.sub(lambda m:' '+m.group(2)+' ' if m.group(1).lower() in SEL_FUNCS
                    else ' '+m.group(2).split(' of ',1)[1]+' ' if m.group(1).lower() in ('nth-child','nth-last-child') and ' of ' in m.group(2)
                    else '',s)
        if n==s: return s
        s=n
def idents(sels):
    out=set()
    for s in sels:
        for kind,name in IDENT.findall(unwrap(s)):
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
                for side,found,note in sides(strip_comments(files[r]),pref):
                    ids[side]|=found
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
