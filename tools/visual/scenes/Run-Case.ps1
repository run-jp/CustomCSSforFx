param([string]$Rev, [string]$Name, [string[]]$Enable = @(), [string[]]$Disable = @(),
      [string]$Js = 'return 1', [int]$X = 0, [int]$Y = 0, [int]$W = 700, [int]$H = 30, [int]$Scale = 3, [int]$Wait = 1)
# Restart Firefox with options, run chrome JS (w = browser window, g = gBrowser), then capture a region.
. $PSScriptRoot\Start-Fx.ps1 -Rev $Rev -Enable $Enable -Disable $Disable | Out-Host
Start-Sleep 2
$pre = "const w=Services.wm.getMostRecentWindow('navigator:browser'); const g=w.gBrowser; w.focus();`n"
Invoke-MnChrome ($pre + $Js) | Out-Host
Start-Sleep $Wait
Save-Zoom "$Shots\$Name.png" $X $Y $W $H $Scale
