param([string]$Rev, [string]$Name, [string[]]$Enable = @(), [string[]]$Disable = @(), [int]$Tab = 3, [int]$Dx = -60, [string]$Probe = '')
# Press the mouse on tab $Tab, move $Dx px (a real OS drag), capture the tab strip mid-drag, then release.
. $PSScriptRoot\Start-Fx.ps1 -Rev $Rev -Enable $Enable -Disable $Disable | Out-Host
Start-Sleep 2
if (-not ('Mouse2' -as [type])) {
  Add-Type @'
using System; using System.Runtime.InteropServices;
public static class Mouse2 {
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, uint d, UIntPtr e);
  public static void Down() { mouse_event(2, 0, 0, 0, UIntPtr.Zero); }
  [DllImport("user32.dll")] public static extern void keybd_event(byte k, byte s, uint f, UIntPtr e);
  public static void Esc() { keybd_event(0x1B, 0, 0, UIntPtr.Zero); keybd_event(0x1B, 0, 2, UIntPtr.Zero); }
  public static void Up() { mouse_event(4, 0, 0, 0, UIntPtr.Zero); }
}
'@
}
$r = Invoke-MnChrome @"
const w=Services.wm.getMostRecentWindow('navigator:browser'); w.focus();
const g=w.gBrowser; g.selectedTab=g.tabs[$Tab]; g.addToMultiSelectedTabs(g.tabs[$Tab+1]);
const q=g.tabs[$Tab].getBoundingClientRect();
return [Math.round(w.mozInnerScreenX+q.x+q.width/2), Math.round(w.mozInnerScreenY+q.y+q.height/2)];
"@
$xy = ($r | ConvertFrom-Json)[3].value
$x = [int]$xy[0]; $y = [int]$xy[1]
[Mouse2]::SetCursorPos($x, $y) | Out-Null; Start-Sleep -Milliseconds 300
[Mouse2]::Down(); Start-Sleep -Milliseconds 200
$steps = 12
for ($i = 1; $i -le $steps; $i++) { [Mouse2]::SetCursorPos($x + [int]($Dx * $i / $steps), $y) | Out-Null; Start-Sleep -Milliseconds 40 }
Start-Sleep -Milliseconds 600
Save-Zoom "$Shots\$Name.png" 0 0 900 34 2
if ($Probe) { Invoke-MnChrome $Probe | Out-Host }
[Mouse2]::Esc(); Start-Sleep -Milliseconds 200; [Mouse2]::Up()
"drag at $x,$y dx $Dx"
