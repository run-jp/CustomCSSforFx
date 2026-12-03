# parse(firefox.js) -> (release defaults, nightly defaults); shared by prefdiff.py and pref_resolve.py
import re
def parse(path):
    rel={}; early={}; stack=[]
    for line in open(path,encoding='utf-8',errors='replace'):
        s=line.strip()
        m=re.match(r'#(ifdef|ifndef|if)\s+(.*)',s)
        if m: stack.append([m.group(1),m.group(2),False]); continue
        if s.startswith('#else') and stack: stack[-1][2]=True; continue
        if s.startswith('#elif') and stack: stack[-1]=['if',s[5:].strip(),False]; continue
        if s.startswith('#endif') and stack: stack.pop(); continue
        m=re.match(r'(?:sticky_)?pref\("([^"]+)",\s*(.*?)\);',s)
        if not m: continue
        k,v=m.group(1),m.group(2)
        # release build: NIGHTLY_BUILD / EARLY_BETA_OR_EARLIER undefined
        release=True; nightly=True
        for kind,cond,inelse in stack:
            prerelease=('NIGHTLY_BUILD' in cond or 'EARLY_BETA' in cond)
            if not prerelease: continue
            # the branch we are in is active on Nightly when the condition holds there
            on_nightly = (kind!='ifndef') != inelse
            if on_nightly: release=False
            else: nightly=False
        if release: rel[k]=v
        if nightly: early[k]=v
    return rel,early
