param([string]$Rev, [string]$Name, [string[]]$Enable = @(), [string[]]$Disable = @(), [int]$W = 700, [int]$H = 30)
# Launch with given options, capture tab strip with pinned tab selected and with a normal tab selected.
. $PSScriptRoot\Start-Fx.ps1 -Rev $Rev -Enable $Enable -Disable $Disable | Out-Host
Start-Sleep 2
foreach ($i in 0, 2) {
  $null = Invoke-MnChrome "const w=Services.wm.getMostRecentWindow('navigator:browser'); w.focus(); w.gBrowser.selectedTab=w.gBrowser.tabs[$i]; return 1"
  Start-Sleep 1
  Save-Zoom "$Shots\$Name-sel$i.png" 0 0 $W $H
}
Save-Screen "$Shots\$Name-full.png" 0 0 1310 110
