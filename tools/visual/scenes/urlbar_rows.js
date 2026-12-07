return (async()=>{ const d=w.document; const PU=w.PlacesUtils; await PU.history.insertMany([1,2,3,4].map(i=>({url:'https://example.org/visual-check/page-'+i, title:'Visual check page '+i+' - a rather long title to see how the row cuts it', visits:[{date:new Date()}]}))); await sleep(500); w.gURLBar.focus(); w.gURLBar.search('visual check'); try { await w.gURLBar.lastQueryContextPromise; } catch (e) {}
 const vis=()=>[...d.querySelectorAll('#urlbar .urlbarView-row')].filter(r=>r.getBoundingClientRect().height);
 for (let i=0; i<40 && vis().filter(r=>r.getAttribute('type')=='history').length<3; i++) await sleep(250);
 await sleep(1000);
 const rows=vis().slice(0,4); if (rows.filter(r=>r.getAttribute('type')=='history').length<3) return {error:'history rows did not appear: '+rows.length+' row(s)'};
 const R=e=>{if(!e)return null; const b=e.getBoundingClientRect(); return [b.x,b.y,b.width,b.height].map(Math.round)};
 return {v:Services.appinfo.version, nova:Services.prefs.getBoolPref('browser.nova.enabled',false), rows: rows.map(r=>({type:r.getAttribute('type'), row:R(r), title:R(r.querySelector('.urlbarView-title')), url:R(r.querySelector('.urlbarView-url'))}))}; })();
