param([string]$Rev = 'master', [string]$Fx = '147', [string]$Name, [string[]]$Enable = @(), [string[]]$Disable = @())
# Restart Firefox $Fx with CCSS $Rev (+options), open the find bar on about:license with a search term, capture the window.
. $PSScriptRoot\Start-Fx.ps1 -Rev $Rev -Fx $Fx -Enable $Enable -Disable $Disable | Out-Null
$script:mnClient.ReceiveTimeout = 20000
Start-Sleep 2
Invoke-MnChrome @'
const w = Services.wm.getMostRecentWindow("navigator:browser"); const g = w.gBrowser; w.focus();
g.selectedTab = g.tabs[3];
return (async () => { const fb = await g.getFindBar(); fb.open(); fb._findField.value = "license"; fb.onFindAgainCommand(false);
  return { v: Services.appinfo.version, hidden: fb.hidden, h: fb.getBoundingClientRect().height, top: fb.getBoundingClientRect().top }; })();
'@ | Out-Host
Start-Sleep 2
Save-Zoom "$Shots\$Name.png" 0 0 1300 760 1
