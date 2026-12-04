Add-Type -AssemblyName System.Drawing
# New-Composite out.png @{L='label'; P='path'; R=@(x,y,w,h); S=2}, @{...}
function New-Composite([string]$Out, [hashtable[]]$Items) {
  $parts = New-Object System.Collections.ArrayList
  foreach ($it in $Items) {
    $src = [Drawing.Bitmap]::FromFile($it.P)
    $r = if ($it.R) { $it.R } else { @(0, 0, $src.Width, $src.Height) }
    $s = if ($it.S) { $it.S } else { 1 }
    $bmp = New-Object Drawing.Bitmap ([int]($r[2] * $s)), ([int]($r[3] * $s))
    $g = [Drawing.Graphics]::FromImage($bmp)
    $g.InterpolationMode = 'NearestNeighbor'; $g.PixelOffsetMode = 'Half'
    $g.DrawImage($src, (New-Object Drawing.Rectangle 0, 0, $bmp.Width, $bmp.Height), (New-Object Drawing.Rectangle $r[0], $r[1], $r[2], $r[3]), 'Pixel')
    $g.Dispose(); $src.Dispose()
    [void]$parts.Add(@{ L = $it.L; B = $bmp })
  }
  $labelH = 34; $pad = 10
  $W = 0; $H = $pad
  foreach ($p in $parts) { if ($p.B.Width -gt $W) { $W = $p.B.Width }; $H += $labelH + $p.B.Height + $pad }
  $W += 2 * $pad
  $outBmp = New-Object Drawing.Bitmap ([int]$W), ([int]$H)
  $g = [Drawing.Graphics]::FromImage($outBmp)
  $g.Clear([Drawing.Color]::White)
  $font = New-Object Drawing.Font 'Yu Gothic UI', 13, ([Drawing.FontStyle]::Bold)
  $y = $pad
  foreach ($p in $parts) {
    $g.DrawString($p.L, $font, [Drawing.Brushes]::Black, $pad, $y + 5)
    $y += $labelH
    $g.DrawImage($p.B, $pad, $y, $p.B.Width, $p.B.Height)
    $g.DrawRectangle([Drawing.Pens]::Silver, $pad - 1, $y - 1, $p.B.Width + 1, $p.B.Height + 1)
    $y += $p.B.Height + $pad
    $p.B.Dispose()
  }
  $outBmp.Save($Out); $g.Dispose(); $outBmp.Dispose()
}
