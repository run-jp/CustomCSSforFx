param([string]$Fx, [string]$Rev, [string]$Name, [string[]]$Enable = @(), [string[]]$Disable = @())
. $PSScriptRoot\Common.ps1
# Restart Firefox $Fx with CCSS $Rev, install the test theme with a header image (scenes\hdrtheme,
# theme_frame -> :root[lwtheme-image]) as a temporary add-on, then capture the tab strip.
. $PSScriptRoot\Start-Fx.ps1 -Fx $Fx -Rev $Rev -Enable $Enable -Disable $Disable | Out-Null
$script:mnClient.ReceiveTimeout = 20000
$js = @'
const {AddonManager}=ChromeUtils.importESModule('resource://gre/modules/AddonManager.sys.mjs');
return (async()=>{
  const f = new FileUtils.File('@HDRTHEME@');
  const a = await AddonManager.installTemporaryAddon(f);
  await new Promise(r => setTimeout(r, 2500));
  const w = Services.wm.getMostRecentWindow('navigator:browser');
  w.gBrowser.selectedTab = w.gBrowser.tabs[2];
  w.document.documentElement.removeAttribute('remotecontrol');
  return {id: a.id, lwthemeImage: w.document.documentElement.getAttribute('lwtheme-image'), version: Services.appinfo.version};
})();
'@
Invoke-MnChrome ($js.Replace('@HDRTHEME@', (Join-Path $PSScriptRoot 'hdrtheme').Replace('\', '\\'))) | ConvertTo-Json -Compress | Out-Host
Start-Sleep 2
Save-Zoom "$Shots\$Name.png" 0 0 900 90 2
