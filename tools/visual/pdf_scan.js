// Records the computed layout and colors of every rendered element of the PDF viewer (the page,
// the secondary menu, the sidebar, the document properties dialog), then of all elements with the
// hidden ones, and of each visible control with the keyboard focus. The viewer runs in a content
// process: open a PDF in the selected tab with --js (for example
// g.selectedBrowser.fixupAndLoadURIString(<file URL>, {triggeringPrincipal: ...}) and a wait), then
// run this with `scene.py run --content-js "$(cat tools/visual/pdf_scan.js)"`. Compare two outputs
// with nova_scenes_compare.py.
return (async()=>{ const res={}; const sleep=ms=>new Promise(r=>setTimeout(r,ms)); const win=window;
 const P=['display','position','box-sizing','width','height','min-width','min-height','margin-top','margin-right','margin-bottom','margin-left','padding-top','padding-right','padding-bottom','padding-left','border-top-width','border-right-width','border-bottom-width','border-left-width','border-top-color','border-left-color','border-right-color','border-bottom-color','border-top-left-radius','border-bottom-right-radius','background-color','background-image','color','fill','font-size','font-weight','line-height','align-items','align-self','justify-content','flex-grow','flex-shrink','flex-basis','gap','text-align','white-space','text-overflow','opacity','visibility','cursor','order','outline-width','box-shadow','list-style-image','-moz-context-properties'];
 const keyOf=e=>{ const parts=[]; let x=e; while(x && x.nodeType==1 && parts.length<6){ let k=x.localName; if(x.id){ parts.unshift(k+'#'+x.id); break;} const cls=(typeof x.className=='string'&&x.className)?'.'+x.className.trim().split(/\s+/).slice(0,2).join('.'):''; const sib=x.parentElement?[...x.parentElement.children].filter(c=>c.localName==x.localName):[]; parts.unshift(k+cls+(sib.length>1?':'+sib.indexOf(x):'')); x=x.parentElement||(x.getRootNode&&x.getRootNode().host); } return parts.join('>'); };
 const all=(root)=>{ const out=[]; const walk=(r)=>{ for(const e of r.querySelectorAll('*')){ out.push(e); if(e.shadowRoot) walk(e.shadowRoot);} }; walk(root); return out; };
 const dump=(tag,win,root,hidden)=>{ const out={}; for(const e of all(root||win.document)){ const r=e.getBoundingClientRect(); if(!hidden&&!(r.width>0&&r.height>0)) continue; const cs=win.getComputedStyle(e); const v=P.map(p=>cs.getPropertyValue(p)).join('|'); let k=keyOf(e); while(out[k]) k+='+'; out[k]=[Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)].join(',')+'|'+v; } res[tag]=out; };
 const d=document; const click=s=>{ const e=d.querySelector(s); if(e) e.click(); return !!e; };
 dump('pdf',win);
 if(click('#secondaryToolbarToggleButton')){ await sleep(600); dump('pdf-secondary',win); click('#secondaryToolbarToggleButton'); await sleep(400); }
 if(click('#viewsManagerToggleButton')||click('#sidebarToggleButton')){ await sleep(900); dump('pdf-sidebar',win); }
 if(click('#documentProperties')){ await sleep(900); dump('pdf-docprops',win); }
 const dp=d.querySelector('dialog[open]'); if(dp){ dp.close(); await sleep(400); }
 // every element, the hidden parts included, and what each visible control looks like with the keyboard focus
 dump('pdf-all',win,null,true);
 const F=['outline-style','outline-width','outline-color','outline-offset','border-top-color','border-top-left-radius','background-color','color','box-shadow']; const fo={};
 for(const e of all(d)){ if(!e.matches('button,select,input,a,[tabindex]')) continue; const r=e.getBoundingClientRect(); if(!(r.width>0&&r.height>0)) continue; e.focus({focusVisible:true}); if(!e.matches(':focus')) continue; await sleep(250); const cs=win.getComputedStyle(e); let k=keyOf(e); while(fo[k]) k+='+'; fo[k]=[0,0,0,0].join(',')+'|'+P.map(p=>p=='outline-width'?F.slice(0,4).map(q=>cs.getPropertyValue(q)).join(' '):F.includes(p)?cs.getPropertyValue(p):'').join('|'); }
 res['pdf-focus']=fo;
 return 'OUT\n'+JSON.stringify(res); })();
