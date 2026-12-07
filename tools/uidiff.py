# usage: uidiff.py <old Firefox tree> <new Firefox tree> <CCSS current/> <out.json>
# Compares ids / CSS selectors / CSS variable definitions between two Firefox trees
# and reports CCSS selectors and var() names whose identifiers vanished in the new tree (ccss_hits).
import os, re, sys, json
old, new, ccss = sys.argv[1:4]
EXT=('.css','.xhtml','.inc','.js','.mjs','.html','.xml','.ftl')
def walk(root):
    for d,_,fs in os.walk(root):
        if '/.git' in d: continue
        for f in fs:
            if f.endswith(EXT):
                p=os.path.join(d,f)
                try: yield os.path.relpath(p,root).replace(os.sep,"/"), open(p,encoding='utf-8',errors='ignore').read()
                except: pass
# (?<![\w-]): not data-l10n-id="x" and the like, which made a removed id look alive (153: #help-button)
ID_RE=re.compile(r'''(?<![\w-])id\s*[=:]\s*["']([A-Za-z][\w-]*)["']''')
CSSID=re.compile(r'#([A-Za-z_][\w-]*)')
CLS=re.compile(r'(?<![\w-])\.([A-Za-z_][\w-]*)')
VARDEF=re.compile(r'(--[\w-]+)\s*:')
WORD=re.compile(r'--[\w-]+|[A-Za-z_][\w-]*')
def strip_comments(s): return re.sub(r'/\*.*?\*/','',s,flags=re.S)
BRACE=re.compile(r'([{}])')
def selector_texts(t):
    # the same strings as re.findall(r'([^{}]+)\{', t), in linear time: each non-empty run
    # between braces that a '{' follows (the regex took ~12 s a tree on 154)
    p=BRACE.split(t)
    return [p[i] for i in range(0,len(p)-1,2) if p[i] and p[i+1]=='{']
def collect(root):
    ids,cssids,classes,vardefs,words={},{},{},{},set()
    for rel,txt in walk(root):
        words.update(WORD.findall(txt))
        if rel.endswith(('.xhtml','.inc','.js','.mjs','.html')):
            for m in ID_RE.findall(txt): ids.setdefault(m,set()).add(rel)
        if rel.endswith('.css'):
            t=strip_comments(txt)
            # selectors only: text before '{'
            for blk in selector_texts(t):
                if ':' in blk and ';' in blk: blk=blk.split(';')[-1]
                for m in CSSID.findall(blk):
                    if not re.fullmatch(r'[0-9a-fA-F]{3,8}',m): cssids.setdefault(m,set()).add(rel)
                for m in CLS.findall(blk): classes.setdefault(m,set()).add(rel)
            for m in VARDEF.findall(t): vardefs.setdefault(m,set()).add(rel)
    return dict(ids=ids,cssids=cssids,classes=classes,vardefs=vardefs,words=words)
A=collect(old); B=collect(new)
out={}
for k in ('ids','cssids','classes','vardefs'):
    out[k+'_removed']={x:sorted(A[k][x]) for x in sorted(set(A[k])-set(B[k]))}
    out[k+'_added']={x:sorted(B[k][x]) for x in sorted(set(B[k])-set(A[k]))}
out['words_gone']=sorted(A['words']-B['words'])
# CustomCSSforFx identifiers
cc={}
for rel,txt in walk(ccss):
    if not rel.endswith('.css'): continue
    t=strip_comments(txt)
    toks=set()
    for blk in selector_texts(t):
        if ':' in blk and ';' in blk: blk=blk.split(';')[-1]
        toks.update('#'+m for m in CSSID.findall(blk) if not re.fullmatch(r'[0-9a-fA-F]{3,8}',m))
        toks.update('.'+m for m in CLS.findall(blk))
        toks.update('['+m for m in re.findall(r'\[([\w-]+)',blk))
    toks.update(re.findall(r'var\((--[\w-]+)',t))
    for x in toks: cc.setdefault(x,set()).add(rel)
gone=set(out['words_gone'])
hits={}
for tok,files in cc.items():
    name=tok.lstrip('#.[')
    if name in gone: hits[tok]=sorted(files)
out['ccss_hits']=dict(sorted(hits.items()))
json.dump(out,open(sys.argv[4],'w'),indent=1,ensure_ascii=False)
for k,v in out.items(): print(k,len(v))
