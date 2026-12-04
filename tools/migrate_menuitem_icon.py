# usage: migrate_menuitem_icon.py <CCSS current/>
# Firefox 143 draws menu icons with `content: var(--menuitem-icon)` on .menu-icon, and sets
# --menuitem-icon itself on many items (.bookmark-item, #context-back, ...). `content` wins over
# the inherited list-style-image, so CCSS icons on those items stop showing.
# This adds `--menuitem-icon: <same value>` right after every `list-style-image: url(...)`
# declaration that does not already have one. Rules that only target tree rows
# (::-moz-tree-*) are skipped. Idempotent.
# NOTE (checked on Firefox 143.0.4): this alone does not work. A relative url() in a custom
# property is resolved against the sheet that uses var() (Firefox's menu.css), so the icons
# disappear. Run tools/menuicon_content.ps1 afterwards: it turns each --menuitem-icon into a
# `content` rule on .menu-icon.
import os,re,sys
DECL=re.compile(r'(?P<indent>[ \t]*)list-style-image\s*:\s*(?P<val>url\([^;{}]*?\)\s*(?:!important)?)\s*;(?P<rest>[^\n]*)')
RULE=re.compile(r'(?P<sel>[^{}]*)\{(?P<body>[^{}]*)\}')
n=0
def fix_body(body):
    global n
    def rep(m):
        global n
        tail=body[m.end():m.end()+200]
        if re.match(r'\s*--menuitem-icon\s*:', tail) or '--menuitem-icon' in m.group('rest'): return m.group(0)
        n+=1
        if m.group('rest').strip():
            return '%slist-style-image: %s; --menuitem-icon: %s;%s'%(m.group('indent'),m.group('val'),m.group('val'),m.group('rest'))
        return '%s\n%s--menuitem-icon: %s;'%(m.group(0),m.group('indent'),m.group('val'))
    return DECL.sub(rep,body)
def split_top(s):
    out,depth,cur=[],0,''
    for ch in s:
        if ch=='(': depth+=1
        elif ch==')': depth-=1
        if ch==',' and depth==0: out.append(cur); cur=''
        else: cur+=ch
    return out+[cur]
def fix_rule(m):
    sel=re.sub(r'/\*.*?\*/','',m.group('sel'),flags=re.S)
    sel=sel.split(';')[-1]
    parts=[s for s in split_top(sel) if s.strip()]
    if parts and all('::-moz-tree' in s for s in parts): return m.group(0)
    return m.group('sel')+'{'+fix_body(m.group('body'))+'}'
for d,_,fs in os.walk(sys.argv[1]):
    for f in fs:
        if not f.endswith('.css'): continue
        p=os.path.join(d,f); t=open(p,encoding='utf-8').read()
        t2=RULE.sub(fix_rule,t)
        if t2!=t: open(p,'w',encoding='utf-8').write(t2)
print('added',n)
