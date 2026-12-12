// Records the computed layout and colors of every rendered element of about:preferences and of
// the dialogs the settings open in their frames (the documents nova_scenes.js does not reach).
// Run it in the browser window with `scene.py run --timeout 300 --js "$(cat tools/visual/dialog_scan.js)"`
// on two versions or settings and compare the two outputs with nova_scenes_compare.py.
return (async()=>{ const res={}; const sp=Services.scriptSecurityManager.getSystemPrincipal();
 const P=['display','position','box-sizing','width','height','min-width','min-height','margin-top','margin-right','margin-bottom','margin-left','padding-top','padding-right','padding-bottom','padding-left','border-top-width','border-right-width','border-bottom-width','border-left-width','border-top-color','border-left-color','border-right-color','border-bottom-color','border-top-left-radius','border-bottom-right-radius','background-color','background-image','color','fill','font-size','font-weight','line-height','align-items','align-self','justify-content','flex-grow','flex-shrink','flex-basis','gap','text-align','white-space','text-overflow','opacity','visibility','cursor','order','outline-width','box-shadow','list-style-image','-moz-context-properties'];
 const keyOf=e=>{ const parts=[]; let x=e; while(x && x.nodeType==1 && parts.length<6){ let k=x.localName; if(x.id){ parts.unshift(k+'#'+x.id); break;} const cls=(typeof x.className=='string'&&x.className)?'.'+x.className.trim().split(/\s+/).slice(0,2).join('.'):''; const sib=x.parentElement?[...x.parentElement.children].filter(c=>c.localName==x.localName):[]; parts.unshift(k+cls+(sib.length>1?':'+sib.indexOf(x):'')); x=x.parentElement||(x.getRootNode&&x.getRootNode().host); } return parts.join('>'); };
 const all=(root)=>{ const out=[]; const walk=(r)=>{ for(const e of r.querySelectorAll('*')){ out.push(e); if(e.shadowRoot) walk(e.shadowRoot);} }; walk(root); return out; };
 const dump=(tag,win,root)=>{ const out={}; for(const e of all(root||win.document)){ const r=e.getBoundingClientRect(); if(!(r.width>0&&r.height>0)) continue; const cs=win.getComputedStyle(e); const v=P.map(p=>cs.getPropertyValue(p)).join('|'); let k=keyOf(e); while(out[k]) k+='+'; out[k]=[Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)].join(',')+'|'+v; } res[tag]=out; };
 const P0='chrome://browser/content/preferences/dialogs/';
 const list=[['applicationManager',null],['browserLanguages',null],['colors',null],['connection',null],['containers','ctn'],['dohExceptions',null],['fonts',null],['languages',null],['permissions',{blockVisible:true,sessionVisible:true,allowVisible:true,prefilledHost:'',permissionType:'cookie'}],['selectBookmark',null],['siteContainer',null],['siteDataRemoveSelected',null],['siteDataSettings',null],['sitePermissions',{permissionType:'camera'}],['syncChooseWhatToSync',null],['translations',null],['vpnSiteRule',null]];
 const t=g.addTab('about:preferences',{triggeringPrincipal:sp}); g.selectedTab=t; await sleep(2500); const cw=t.linkedBrowser.contentWindow;
 dump('prefs-page',cw);
 for(const [name,arg0] of list){
  try{
   let arg=arg0; if(arg==='ctn'){ let CIS; for(const u of ['moz-src:///toolkit/components/contextualidentity/ContextualIdentityService.sys.mjs','resource://gre/modules/ContextualIdentityService.sys.mjs','resource:///modules/ContextualIdentityService.sys.mjs']){ try{ CIS=ChromeUtils.importESModule(u).ContextualIdentityService; break;}catch(e){} } const id=CIS.getPublicIdentityFromId(1); id.name=CIS.getUserContextLabel(1); arg={userContextId:1,identity:id}; }
   cw.gSubDialog.open(P0+name+'.xhtml',{features:'resizable=yes'},arg||undefined); await sleep(2500);
   const dlg=cw.gSubDialog._topDialog; const fw=dlg._frame.contentWindow;
   dump('dlg-'+name,fw); dump('box-'+name,cw,cw.document.querySelector('.dialogBox:not([hidden])')||cw.document.querySelector('.dialogBox'));
   dlg.close(); await sleep(800);
  }catch(e){ res['dlg-'+name]={e:String(e)}; }
 }
 g.removeTab(t);
 return 'OUT\n'+JSON.stringify(res); })();
