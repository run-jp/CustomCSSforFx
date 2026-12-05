// usage: node syntaxcheck.js <CCSS repo> <old rev> <new rev>
// Parses every CSS file changed between two revisions in Chromium (constructable
// stylesheets) and compares the number of rules, nested rules included. A drop
// means a selector or block no longer parses. Chromium does not read
// @-moz-document blocks or -moz-pref() media queries the way Firefox does, so those
// parts are counted as Chromium sees them on both sides.
// A renamed or copied file (git's R/C) is compared old path against new path (review,
// 2026-12-05: a file renamed and edited, R096, was in neither list and the run ended "0 files").
// An added file has no old version, and Chromium drops Firefox-only rules (-moz-*), so a count
// alone cannot tell a parse error: it is listed as NEW, and the procedure checks it in Firefox.
// Removed files are listed too.
const {execFileSync}=require('child_process');
const {chromium}=require('playwright');
const [repo,a,b]=process.argv.slice(2);
const git=(...x)=>execFileSync('git',['-C',repo,...x],{encoding:'utf8',maxBuffer:1<<28});
const pairs=[], added=[], removed=[], other=[];
for(const line of git('diff','--name-status','-M','-C',a,b,'--','*.css').split('\n').filter(Boolean)){
  const [st,...p]=line.split('\t');
  if(st=='M') pairs.push([p[0],p[0]]);
  else if(st[0]=='R'||st[0]=='C') pairs.push([p[0],p[1]]);
  else if(st=='A') added.push(p[0]);
  else if(st=='D') removed.push(p[0]);
  else other.push(line);
}
(async()=>{
  const br=await chromium.launch(); const pg=await br.newPage();
  let bad=0;
  const cnt=async (rev,f)=>pg.evaluate(t=>{const s=new CSSStyleSheet();s.replaceSync(t);
    const walk=rs=>[...rs].reduce((n,r)=>n+1+(r.cssRules?walk(r.cssRules):0),0);return walk(s.cssRules);}, git('show',`${rev}:${f}`));
  for(const [fa,fb] of pairs){
    const x=await cnt(a,fa), y=await cnt(b,fb);
    const name=fa==fb?fb:`${fa} => ${fb}`;
    if(y<x){bad++;console.log('FEWER',x,'->',y,name);} else console.log('ok',x,'->',y,name);
  }
  for(const f of added) console.log('NEW (not compared: no old version; check it in Firefox)',f);
  for(const f of removed) console.log('REMOVED',f);
  for(const l of other){bad++;console.log('UNHANDLED (not compared)',l);}
  console.log(pairs.length,'changed or renamed files,',bad,'with fewer rules or unhandled;',added.length,'added files not compared,',removed.length,'removed'); await br.close(); process.exit(bad?1:0);
})();
