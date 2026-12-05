// usage: node syntaxcheck.js <CCSS repo> <old rev> <new rev>
// Parses every CSS file changed (not added) between two revisions in Chromium (constructable
// stylesheets) and compares the number of rules, nested rules included. A drop
// means a selector or block no longer parses. Chromium does not read
// @-moz-document blocks or -moz-pref() media queries the way Firefox does, so those
// parts are counted as Chromium sees them on both sides.
const {execFileSync}=require('child_process');
const {chromium}=require('playwright');
const [repo,a,b]=process.argv.slice(2);
const git=(...x)=>execFileSync('git',['-C',repo,...x],{encoding:'utf8',maxBuffer:1<<28});
const files=git('diff','--name-only','--diff-filter=M',a,b,'--','*.css').split('\n').filter(Boolean);
// added files have no old version to compare with, and Chromium drops Firefox-only rules
// (-moz-*), so a count alone cannot tell a parse error: list them, so that "0 files" does not
// read as "checked" (review, 2026-12-05); the procedure checks them in Firefox
const added=git('diff','--name-only','--diff-filter=A',a,b,'--','*.css').split('\n').filter(Boolean);
(async()=>{
  const br=await chromium.launch(); const pg=await br.newPage();
  let bad=0;
  for(const f of files){
    const cnt=async rev=>pg.evaluate(t=>{const s=new CSSStyleSheet();s.replaceSync(t);
      const walk=rs=>[...rs].reduce((n,r)=>n+1+(r.cssRules?walk(r.cssRules):0),0);return walk(s.cssRules);}, git('show',`${rev}:${f}`));
    const x=await cnt(a), y=await cnt(b);
    if(y<x){bad++;console.log('FEWER',x,'->',y,f);} else console.log('ok',x,'->',y,f);
  }
  for(const f of added) console.log('NEW (not compared: no old version; check it in Firefox)',f);
  console.log(files.length,'changed files,',bad,'with fewer rules;',added.length,'added files not compared'); await br.close(); process.exit(bad?1:0);
})();
