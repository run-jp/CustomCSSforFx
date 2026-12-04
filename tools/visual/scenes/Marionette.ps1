# Minimal Marionette client. Dot-source, then: Connect-Mn; Invoke-MnChrome 'return 1+1'
$script:mnId = 0
function Connect-Mn([int]$Port = 2828) {
  for ($i = 0; $i -lt 60; $i++) {
    try {
      $script:mnClient = New-Object Net.Sockets.TcpClient('127.0.0.1', $Port)
      $script:mnClient.ReceiveTimeout = 30000
      $script:mnStream = $script:mnClient.GetStream()
      $null = Read-MnPacket
      $r = Send-Mn 'WebDriver:NewSession' @{ capabilities = @{} }
      if ($r -notmatch 'sessionId') { throw "no session: $r" }
      $null = Send-Mn 'Marionette:SetContext' @{ value = 'chrome' }
      return
    } catch { try { $script:mnClient.Close() } catch {}; Start-Sleep -Milliseconds 1000 }
  }
  throw 'could not connect to marionette'
}
function Read-MnPacket {
  $len = ''
  while ($true) { $b = $script:mnStream.ReadByte(); if ($b -lt 0) { throw "marionette EOF" }; $c = [char]$b; if ($c -eq ':') { break }; $len += $c }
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
function Invoke-MnChrome([string]$Script) {
  Send-Mn 'WebDriver:ExecuteScript' @{ script = $Script; args = @() }
}
function Save-Screen([string]$Path, [int]$X = 0, [int]$Y = 0, [int]$W = 0, [int]$H = 0) {
  Add-Type -AssemblyName System.Windows.Forms, System.Drawing
  $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
  if ($W -eq 0) { $W = $b.Width; $H = $b.Height }
  $bmp = New-Object Drawing.Bitmap $W, $H
  $g = [Drawing.Graphics]::FromImage($bmp)
  $g.CopyFromScreen((New-Object Drawing.Point $X, $Y), [Drawing.Point]::Empty, (New-Object Drawing.Size $W, $H))
  $bmp.Save($Path); $g.Dispose(); $bmp.Dispose()
}

function Save-Zoom([string]$Path, [int]$X, [int]$Y, [int]$W, [int]$H, [int]$Scale = 3) {
  Add-Type -AssemblyName System.Windows.Forms, System.Drawing
  $bmp = New-Object Drawing.Bitmap $W, $H
  $g = [Drawing.Graphics]::FromImage($bmp)
  $g.CopyFromScreen((New-Object Drawing.Point $X, $Y), [Drawing.Point]::Empty, (New-Object Drawing.Size $W, $H))
  $big = New-Object Drawing.Bitmap ($W * $Scale), ($H * $Scale)
  $g2 = [Drawing.Graphics]::FromImage($big)
  $g2.InterpolationMode = [Drawing.Drawing2D.InterpolationMode]::NearestNeighbor
  $g2.PixelOffsetMode = [Drawing.Drawing2D.PixelOffsetMode]::Half
  $g2.DrawImage($bmp, 0, 0, $W * $Scale, $H * $Scale)
  $big.Save($Path); $g.Dispose(); $g2.Dispose(); $bmp.Dispose(); $big.Dispose()
}
function Connect-MnExisting([int]$Port = 2828) {
  $script:mnClient = New-Object Net.Sockets.TcpClient('127.0.0.1', $Port)
  $script:mnStream = $script:mnClient.GetStream()
  $null = Read-MnPacket
  $null = Send-Mn 'WebDriver:NewSession' @{ capabilities = @{} }
  $null = Send-Mn 'Marionette:SetContext' @{ value = 'chrome' }
}

