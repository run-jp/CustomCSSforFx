param([string]$Rev = 'master', [string]$Theme, [string]$Name)
# Restart, switch the built-in theme ($Theme: an add-on id), then capture toolbars.
. $PSScriptRoot\Start-Fx.ps1 -Rev $Rev | Out-Null
$script:mnClient.ReceiveTimeout = 20000
Invoke-MnChrome @"
const {AddonManager}=ChromeUtils.importESModule('resource://gre/modules/AddonManager.sys.mjs');
return (async()=>{ const a=await AddonManager.getAddonByID('$Theme'); await a.enable(); return a.id; })();
"@ | Out-Host
Start-Sleep 3
Save-Zoom "$Shots\$Name.png" 0 0 900 100 2
