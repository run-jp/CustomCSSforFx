return (async()=>{ for(let i=0;i<25;i++) g.addTrustedTab('about:blank'); await sleep(2000);
 const d=w.document; const R=e=>{if(!e)return null; const b=e.getBoundingClientRect(); return [b.x,b.right].map(x=>Math.round(x*1000)/1000)};
 const sp=d.querySelector('#TabsToolbar toolbarspring');
 return {v:Services.appinfo.version, spring: sp&&[R(sp), w.getComputedStyle(sp).minWidth, w.getComputedStyle(sp).flex], tabs:R(d.getElementById('tabbrowser-tabs')), scrollbox:R(d.getElementById('tabbrowser-arrowscrollbox')), newtab:R(d.getElementById('tabs-newtab-button')), alltabs:R(d.getElementById('alltabs-button')), last:R(g.tabs.at(-1)), rows: new Set(g.tabs.map(t=>Math.round(t.getBoundingClientRect().y))).size}; })();
