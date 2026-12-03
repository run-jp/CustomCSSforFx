# usage: trust_panel.py <CCSS current/>
# Adds rules for the trust panel icon (#trust-icon-container, pref
# browser.urlbar.trustPanel.featureGate, Nightly default from Fx148, release default
# from Fx149). With the trust panel, Firefox hides #identity-icon-box and
# #tracking-protection-icon-container and shows one icon whose class is "secure" or
# "insecure" (plus "file", "inactive", "chickletShown").
# Mapping used here:  .verifiedDomain (plain HTTPS) -> #trust-icon-container.secure
#                     (.verifiedIdentity, EV certificates, has no equivalent)
#                     .notSecure (and the other insecure states) -> #trust-icon-container.insecure
# Every rule head that styles the old icon or box by state gets the new selector
# appended; nothing is removed.
import os,re,sys
root=sys.argv[1]
SEC=re.compile(r'\.verifiedDomain\b'); INS=re.compile(r'\.notSecure\b')
def heads(t):
    # (start, end) of each rule head; '{' ends a head, ';' '}' start a new one
    i=0;s=0;depth=0
    for m in re.finditer(r'[{};]',t):
        c=m.group(0)
        if c=='{':
            yield s,m.start()
        s=m.end()
def add_state(path,need):
    p=os.path.join(root,path); t=open(p,encoding='utf-8').read(); out=[];last=0;n=0
    for a,b in heads(t):
        h=t[a:b]
        hs=re.sub(r'/\*.*?\*/','',h,flags=re.S).strip()
        if hs.startswith('@') or not need(hs): continue
        new=[]
        suffix=re.search(r'(:hover|:is\(\[open\],:hover:active\)|:is\(:hover,\[open\],:hover:active\))\s*$',h.strip())
        sfx=suffix.group(1) if suffix else ''
        pre=':root[lwtheme]:-moz-lwtheme-brighttext:not([style*=\'--lwt-header-image\']) ' if 'brighttext' in h else (':root[lwtheme]:not([style*=\'--lwt-header-image\']) ' if ':root[lwtheme]' in h else '')
        if SEC.search(h): new.append(pre+'#urlbar[pageproxystate="valid"] #trust-icon-container.secure:not(.file)'+sfx)
        if INS.search(h): new.append(pre+'#urlbar[pageproxystate="valid"] #trust-icon-container.insecure:not(.file)'+sfx)
        if not new: continue
        out.append(t[last:b].rstrip()+',\n'+',\n'.join(new)+' '); last=b; n+=1
    out.append(t[last:]); open(p,'w',encoding='utf-8').write(''.join(out)); print(n,'rules',path)
icon=lambda h: re.search(r'#identity-icon\b|#connection-icon\b',h) and not re.search(r'trust-icon',h)
for f in ('identitybox_padlock_icon_arrow','identitybox_padlock_icon_classic','identitybox_padlock_icon_classic2',
          'identitybox_padlock_icon_modern','identitybox_padlock_icon_modern2'):
    add_state('css/locationbar/%s.css'%f,icon)
for f in ('css/buttons/icons_custom_icons_fx88.css','css/buttons/icons_custom_icons_fx88_colorized.css'):
    add_state(f,icon)
# colors of the box by state (the rules have no #identity-icon in them)
add_state('css/locationbar/identitybox_colors.css',lambda h: '#urlbar' in h and not re.search(r'#identity-icon|trust-icon|>',h))
def rep(path,a,b):
    p=os.path.join(root,path); t=open(p,encoding='utf-8').read()
    if a not in t: sys.exit('not found in %s: %r'%(path,a))
    open(p,'w',encoding='utf-8').write(t.replace(a,b,1)); print('ok',path)
rep('css/locationbar/identitybox_padlock_icon_hidden.css','#urlbar #connection-icon {','#urlbar #connection-icon,\n#urlbar[pageproxystate="valid"] #trust-icon-container:not(.chickletShown) {')
rep('css/locationbar/identitybox_labels_hidden.css','#identity-icon-label,\n#identity-icon-labels {','#identity-icon-label,\n#identity-icon-labels,\n#trust-label {')
rep('css/locationbar/urlbar_background_color.css','#page-action-buttons,#identity-icon-box,','#page-action-buttons,#identity-icon-box,#trust-icon-container,')
for a in ('#urlbar-container :is(#tracking-protection-icon-container,.identity-box-button,.urlbar-page-action):hover {',
          '#urlbar-container :is(#tracking-protection-icon-container,.identity-box-button,.urlbar-page-action):is([open],[checked],:hover:active,:active) {'):
    rep('css/locationbar/urlbar_icons_aero_appearance.css',a,a.replace('#tracking-protection-icon-container,','#tracking-protection-icon-container,#trust-icon-container,'))
