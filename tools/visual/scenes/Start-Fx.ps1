param([string]$Rev = 'master', [string[]]$Enable = @(), [string[]]$Disable = @(), [string]$Fx = $(if ($env:CCSS_FX) { $env:CCSS_FX } else { '141' }))
. $PSScriptRoot\Common.ps1
# Restart Firefox $Fx (default 141, or $env:CCSS_FX) with CCSS from $Rev, connect Marionette, ensure 2 pinned tabs + 3 normal tabs.
Get-Process firefox -ErrorAction SilentlyContinue | Stop-Process -Force
while (Get-Process firefox -ErrorAction SilentlyContinue) { Start-Sleep -Milliseconds 300 }
Start-Sleep 1
& $PSScriptRoot\Set-Ccss.ps1 -Rev $Rev -Enable $Enable -Disable $Disable -Profile $Work\profiles\fx$Fx
# start from a fresh session (no leftover tab groups or tab order)
Remove-Item -Recurse -Force -ErrorAction SilentlyContinue $Work\profiles\fx$Fx\sessionstore.jsonlz4, $Work\profiles\fx$Fx\sessionstore-backups
Start-Process $Work\fx$Fx\firefox.exe -ArgumentList '-profile', "$Work\profiles\fx$Fx", '-no-remote', '-marionette', '-remote-allow-system-access'
. $PSScriptRoot\Marionette.ps1
Connect-Mn
Start-Sleep 3
Invoke-MnChrome @'
const w = Services.wm.getMostRecentWindow("navigator:browser");
const g = w.gBrowser;
const urls = ["about:robots","about:mozilla","about:logo","about:license","about:credits"];
while (g.tabs.length < 5) g.addTrustedTab(urls[g.tabs.length]);
for (let i = 0; i < 2; i++) if (!g.tabs[i].pinned) g.pinTab(g.tabs[i]);
w.moveTo(0, 0); w.resizeTo(1300, 760);
w.focus();
return {pinned: g.tabs.filter(t => t.pinned).length, tabs: g.tabs.length};
'@



