# Shared helpers for the visual check (dot-source this file).
# Marionette client (chrome context), screen capture, real mouse/keyboard input, CCSS install.
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
if (-not ('VisInput' -as [type])) {
  Add-Type @'
using System; using System.Runtime.InteropServices;
public static class VisInput {
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, uint d, UIntPtr e);
  [DllImport("user32.dll")] public static extern void keybd_event(byte k, byte s, uint f, UIntPtr e);
  public static void RightClick(int x, int y) {
    SetCursorPos(x, y); System.Threading.Thread.Sleep(150);
    mouse_event(8, 0, 0, 0, UIntPtr.Zero); System.Threading.Thread.Sleep(60); mouse_event(16, 0, 0, 0, UIntPtr.Zero);
  }
  public static void Esc() { keybd_event(0x1B, 0, 0, UIntPtr.Zero); keybd_event(0x1B, 0, 2, UIntPtr.Zero); }
}
'@
}

$script:mnId = 0
function Connect-Mn([int]$Port = 2828, [int]$Tries = 90) {
  for ($i = 0; $i -lt $Tries; $i++) {
    try {
      $script:mnClient = New-Object Net.Sockets.TcpClient('127.0.0.1', $Port)
      $script:mnClient.ReceiveTimeout = 30000
      $script:mnStream = $script:mnClient.GetStream()
      $null = Read-MnPacket
      $r = Send-Mn 'WebDriver:NewSession' @{ capabilities = @{} }
      if ($r -notmatch 'sessionId') { throw "no session: $r" }
      $null = Send-Mn 'Marionette:SetContext' @{ value = 'chrome' }
      $null = Send-Mn 'WebDriver:SetTimeouts' @{ script = 90000 }
      $script:mnClient.ReceiveTimeout = 100000
      return
    } catch { try { $script:mnClient.Close() } catch {}; Start-Sleep -Milliseconds 1000 }
  }
  throw 'could not connect to marionette'
}
function Read-MnPacket {
  $len = ''
  while ($true) { $b = $script:mnStream.ReadByte(); if ($b -lt 0) { throw 'marionette EOF' }; $c = [char]$b; if ($c -eq ':') { break }; $len += $c }
  $n = [int]$len; $buf = New-Object byte[] $n; $off = 0
  while ($off -lt $n) { $off += $script:mnStream.Read($buf, $off, $n - $off) }
  [Text.Encoding]::UTF8.GetString($buf)
}
function Send-Mn([string]$Cmd, $Params) {
  $script:mnId++
  $json = ConvertTo-Json -Compress -Depth 10 @(0, $script:mnId, $Cmd, $Params)
  $bytes = [Text.Encoding]::UTF8.GetBytes($json)
  $hdr = [Text.Encoding]::ASCII.GetBytes("$($bytes.Length):")
  $script:mnStream.Write($hdr, 0, $hdr.Length); $script:mnStream.Write($bytes, 0, $bytes.Length)
  Read-MnPacket
}
# Runs chrome-context JS. `w` (browser window) and `g` (gBrowser) are predefined; `sleep(ms)` returns a promise.
# The script may return a promise. Returns the result value; throws on a JS error.
function Invoke-Js([string]$Script) {
  $pre = "const w=Services.wm.getMostRecentWindow('navigator:browser'); const g=w.gBrowser; const sleep=ms=>new Promise(r=>w.setTimeout(r,ms));`n"
  $raw = Send-Mn 'WebDriver:ExecuteScript' @{ script = $pre + $Script; args = @() }
  $r = $raw | ConvertFrom-Json
  if ($r[2]) { throw "JS error: $($r[2].message)" }
  $r[3].value
}

function Save-Rect([string]$Path, [int]$X, [int]$Y, [int]$W, [int]$H) {
  $bmp = New-Object Drawing.Bitmap $W, $H
  $g = [Drawing.Graphics]::FromImage($bmp)
  $g.CopyFromScreen((New-Object Drawing.Point $X, $Y), [Drawing.Point]::Empty, (New-Object Drawing.Size $W, $H))
  $bmp.Save($Path, [Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()
}
function Hide-Cursor { [VisInput]::SetCursorPos(2500, 1590) | Out-Null }

# Exports current/ of $Repo at $Rev into $ProfileDir\chrome and toggles @import lines of userChrome.css.
function Install-Ccss([string]$Repo, [string]$Rev, [string]$ProfileDir, [string[]]$Enable = @(), [string[]]$Disable = @(), [switch]$DisableAll) {
  $chrome = Join-Path $ProfileDir 'chrome'
  if (Test-Path $chrome) { Remove-Item -Recurse -Force $chrome }
  New-Item -ItemType Directory -Force $ProfileDir | Out-Null
  $tmp = Join-Path $env:TEMP "ccss-vis-$PID"
  if (Test-Path $tmp) { Remove-Item -Recurse -Force $tmp }
  New-Item -ItemType Directory -Force $tmp | Out-Null
  $tarFile = Join-Path $tmp 'c.tar'
  git -C $Repo archive --format=tar -o $tarFile $Rev current
  if ($LASTEXITCODE) { throw "git archive failed for $Rev" }
  tar -xf $tarFile -C $tmp
  Move-Item (Join-Path $tmp 'current') $chrome
  Remove-Item -Recurse -Force $tmp
  $uc = Join-Path $chrome 'userChrome.css'
  $text = [IO.File]::ReadAllText($uc)
  $log = @()
  if ($DisableAll) {
    $pat = '(?m)^(@import "\./css/[^"]*\.css";)'
    $log += "disable all: $([regex]::Matches($text, $pat).Count)"
    $text = [regex]::Replace($text, $pat, '/* $1')
  }
  # 'name' -> css/<any folder>/name.css; 'folder/name' -> css/folder/name.css; 'config/name' -> config/name.css
  function Get-Path($n) {
    if ($n -like 'config/*') { [regex]::Escape($n) }
    elseif ($n.Contains('/')) { 'css/' + [regex]::Escape($n) }
    else { 'css/[^"]*/' + [regex]::Escape($n) }
  }
  foreach ($n in $Disable) {
    $pat = '(?m)^(@import "\./' + (Get-Path $n) + '\.css";)'
    $c = [regex]::Matches($text, $pat).Count
    if ($c -eq 0) { throw "option not found or already off: $n" }
    $text = [regex]::Replace($text, $pat, '/* $1'); $log += "disable $n"
  }
  foreach ($n in $Enable) {
    $pat = '/\* ?(@import "\./' + (Get-Path $n) + '\.css";)'
    $c = [regex]::Matches($text, $pat).Count
    if ($c -eq 0) { throw "option not found or already on: $n" }
    $text = [regex]::Replace($text, $pat, '$1'); $log += "enable $n"
  }
  [IO.File]::WriteAllText($uc, $text)
  $log
}

function Stop-Fx {
  Get-Process firefox -ErrorAction SilentlyContinue | Stop-Process -Force
  for ($i = 0; $i -lt 50 -and (Get-Process firefox -ErrorAction SilentlyContinue); $i++) { Start-Sleep -Milliseconds 200 }
  Start-Sleep -Milliseconds 500
}
