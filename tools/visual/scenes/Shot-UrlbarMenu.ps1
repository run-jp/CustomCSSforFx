param([string]$Rev, [string]$Name, [string[]]$Enable = @(), [string]$Query = 'rather-long', [int]$Row = 2, [switch]$StripOld)
# Fx142: open the URL bar results, select a row and capture the popup (result "..." menu button).
# -StripOld removes the old class .urlbarView-button-menu, as a later Firefox that adds only the new name would.
. $PSScriptRoot\Start-Fx.ps1 -Rev $Rev -Enable $Enable | Out-Host
Start-Sleep 2
$strip = if ($StripOld) { 'true' } else { 'false' }
Invoke-MnChrome @"
return (async () => {
const w=Services.wm.getMostRecentWindow('navigator:browser'); w.focus();
w.gURLBar.focus(); w.gURLBar.search('$Query');
for (let i=0;i<50 && !(w.gURLBar.view.isOpen && w.document.querySelectorAll('.urlbarView-row:not([hidden])').length>$Row);i++) await new Promise(r=>w.setTimeout(r,100));
if ($strip) for (const b of w.document.querySelectorAll('.urlbarView-button-result-menu')) b.classList.remove('urlbarView-button-menu');
w.gURLBar.view.selectedRowIndex = $Row;
await new Promise(r=>w.setTimeout(r,300));
const row=w.document.querySelectorAll('.urlbarView-row:not([hidden])')[$Row];
const b=row.querySelector('.urlbarView-button-result-menu');
const rr=x=>{const q=x.getBoundingClientRect(); return [q.x,q.y,q.width,q.height].map(Math.round).join(',')};
const cs=w.getComputedStyle(b);
// which element is on top at the centre of the button
const q=b.getBoundingClientRect(); const top=w.document.elementFromPoint(q.x+q.width/2, q.y+q.height/2);
return {cls:b.className, z:cs.zIndex, pos:cs.position, row:rr(row), btn:rr(b), top: top && (top.className||top.localName), sx:w.mozInnerScreenX, sy:w.mozInnerScreenY};
})();
"@ | Out-Host
Start-Sleep 1
Save-Screen "$Shots\$Name.png" 0 0 1310 420
