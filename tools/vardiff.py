# usage: vardiff.py <tree A> <tree B> <CCSS current/>
# For CSS variables that CCSS reads or overrides, list those whose value changed between
# two Firefox trees: either the definition text itself (whitespace-normalised) or, after
# following var() references inside Firefox's CSS, the value it resolves to (a token it
# points at changed, e.g. 150 --border-color-interactive under --input-border-color).
#
# Sections, most important first:
#  borrowed   - CCSS reads the variable but never sets it. Its look follows Firefox's value,
#               so a change here changes CCSS's look (150 urlbar_background_old_colors).
#               Decide whether to keep following Firefox or write the old value directly.
#  overridden - CCSS sets the variable itself; Firefox's own value matters only where the
#               CCSS rule does not apply.
# Each entry: "- / +" = definition text, "resolved - / +" = values after following var()
# (only shown when they differ from the text). Several values = several contexts
# (light/dark, density, :root vs. a panel); light-dark(a, b) is left as is. Within a
# section, entries where a value went away come first; entries that only gained values
# (usually a new page, theme or window type defining the token) come after.
import os,re,sys
MAXV=12
def defs(root):
    m={}
    for d,_,fs in os.walk(root):
        for f in fs:
            if f.endswith('.css'):
                t=re.sub(r'/\*.*?\*/','',open(os.path.join(d,f),encoding='utf-8',errors='ignore').read(),flags=re.S)
                for k,v in re.findall(r'(--[\w-]+)\s*:\s*([^;{}]+)',t):
                    m.setdefault(k,set()).add(' '.join(v.split()))
    return m
def split_var(s,i):
    # s[i:] starts with "var(": return (name, fallback or None, end index)
    j=i+4; depth=1; k=j
    while k<len(s) and depth:
        if s[k]=='(': depth+=1
        elif s[k]==')': depth-=1
        k+=1
    inner=s[j:k-1]; c=inner.find(',')
    name=(inner if c<0 else inner[:c]).strip()
    fb=None if c<0 else inner[c+1:].strip()
    return name,fb,k
def resolve(D,text,seen,depth=0):
    # all values text can take after following var(); capped at MAXV
    # (walk the sets in sorted order: with python3 -I the hash seed changes on every run,
    # and which values stay under the cap must not depend on it)
    i=text.find('var(')
    if i<0 or depth>12: return {text}
    name,fb,k=split_var(text,i)
    head,tail=text[:i],text[k:]
    if name in seen: subs={'<cycle %s>'%name}
    elif name in D: subs=set()
    else: subs=resolve(D,fb,seen,depth+1) if fb is not None else {'<unset %s>'%name}
    if name in D and name not in seen:
        for v in sorted(D[name]):
            subs|=resolve(D,v,seen|{name},depth+1)
            if len(subs)>MAXV: break
    out=set()
    for s in sorted(subs):
        for r in sorted(resolve(D,head+s+tail,seen,depth+1)):
            out.add(r)
            if len(out)>MAXV: return out|{'…'}
    return out
def resolved(D,name):
    out=set()
    for v in sorted(D.get(name,())):
        out|=resolve(D,v,{name})
    return out
A,B=defs(sys.argv[1]),defs(sys.argv[2])
reads,sets={},{}
for d,_,fs in os.walk(sys.argv[3]):
    for f in fs:
        if f.endswith('.css'):
            t=re.sub(r'/\*.*?\*/','',open(os.path.join(d,f),encoding='utf-8',errors='ignore').read(),flags=re.S)
            for v in set(re.findall(r'var\(\s*(--[\w-]+)',t)): reads.setdefault(v,set()).add(f)
            for v in set(re.findall(r'(--[\w-]+)\s*:',t)): sets.setdefault(v,set()).add(f)
j=lambda s:' | '.join(sorted(s))[:400]
sec={'borrowed':[],'overridden':[]}
for v in sorted(set(reads)|set(sets)):
    a,b=A.get(v,set()),B.get(v,set())
    if not (a or b): continue
    ra,rb=resolved(A,v),resolved(B,v)
    if a==b and ra==rb: continue
    files=reads.get(v,set())|sets.get(v,set())
    kind='overridden' if v in sets else 'borrowed'
    e='%s  [%d CCSS files%s]'%(v,len(files),': '+', '.join(sorted(files)) if kind=='borrowed' and len(files)<=4 else '')
    if a!=b: e+='\n   - %s\n   + %s'%(j(a-b),j(b-a))
    else: e+='\n   (definition text unchanged)'
    if (ra,rb)!=(a,b) and ra!=rb: e+='\n   resolved - %s\n   resolved + %s'%(j(ra-rb),j(rb-ra))
    # values that went away = a real change; only new values = new contexts (a new page or theme)
    added_only=(a<=b) and (ra<=rb)
    if added_only: e+='\n   (only new values: probably a new context such as a new page, theme or window type)'
    sec[kind].append((added_only,e))
for k,title in (('borrowed','CCSS reads, never sets: its look follows these changes'),('overridden','CCSS sets these itself')):
    print('## %s (%s)'%(k,title))
    for _,e in sorted(sec[k],key=lambda x:x[0]): print(e)
