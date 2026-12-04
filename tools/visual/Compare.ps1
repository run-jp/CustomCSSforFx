param(
  [Parameter(Mandatory)][string]$A,       # folder from Shoot.ps1 (the "before" side)
  [Parameter(Mandatory)][string]$B,       # folder from Shoot.ps1 (the "after" side)
  [Parameter(Mandatory)][string]$Out,     # report folder (index.html + img/)
  [string]$LabelA = '', [string]$LabelB = '',
  [int]$Tolerance = 24                    # per-pixel |dR|+|dG|+|dB| below this counts as equal
)
# Compares two capture sets scene by scene and writes a self-contained HTML report.
$ErrorActionPreference = 'Stop'
# screenshots and reports are never written inside the repository (procedure 3.5.1)
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path.TrimEnd('\') + '\'
if (([IO.Path]::GetFullPath($Out).TrimEnd('\') + '\').StartsWith($repoRoot, [StringComparison]::OrdinalIgnoreCase)) { throw "-Out $Out is inside the repository; write screenshots and reports outside it" }
Add-Type -AssemblyName System.Drawing
if (-not ('VisDiff' -as [type])) {
  Add-Type -ReferencedAssemblies System.Drawing @'
using System; using System.Drawing; using System.Drawing.Imaging; using System.Runtime.InteropServices;
public static class VisDiff {
  static int[] Px(Bitmap b) {
    var d = b.LockBits(new Rectangle(0, 0, b.Width, b.Height), ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
    var a = new int[b.Width * b.Height]; Marshal.Copy(d.Scan0, a, 0, a.Length); b.UnlockBits(d); return a;
  }
  // returns {changed, x0, y0, x1, y1}; writes a diff image: B faded, changed pixels red
  public static int[] Run(string pa, string pb, string pout, int tol) {
    using (var ba = new Bitmap(pa)) using (var bb = new Bitmap(pb)) {
      int w = Math.Max(ba.Width, bb.Width), h = Math.Max(ba.Height, bb.Height);
      var A = Px(ba); var B = Px(bb); var O = new int[w * h];
      int n = 0, x0 = w, y0 = h, x1 = -1, y1 = -1;
      for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) {
        bool ina = x < ba.Width && y < ba.Height, inb = x < bb.Width && y < bb.Height;
        int ca = ina ? A[y * ba.Width + x] : 0, cb = inb ? B[y * bb.Width + x] : 0;
        int dd = Math.Abs(((ca >> 16) & 255) - ((cb >> 16) & 255)) + Math.Abs(((ca >> 8) & 255) - ((cb >> 8) & 255)) + Math.Abs((ca & 255) - (cb & 255));
        bool diff = ina != inb || dd >= tol;
        if (diff) { n++; if (x < x0) x0 = x; if (y < y0) y0 = y; if (x > x1) x1 = x; if (y > y1) y1 = y; O[y * w + x] = unchecked((int)0xFFFF0000); }
        else { int c = inb ? cb : ca; int r = 255 - (255 - ((c >> 16) & 255)) / 4, g = 255 - (255 - ((c >> 8) & 255)) / 4, bl = 255 - (255 - (c & 255)) / 4; O[y * w + x] = unchecked((int)0xFF000000) | (r << 16) | (g << 8) | bl; }
      }
      using (var bo = new Bitmap(w, h, PixelFormat.Format32bppArgb)) {
        var d = bo.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.WriteOnly, PixelFormat.Format32bppArgb);
        Marshal.Copy(O, 0, d.Scan0, O.Length); bo.UnlockBits(d); bo.Save(pout, ImageFormat.Png);
      }
      return new int[] { n, x0, y0, x1, y1, w * h };
    }
  }
  // side-by-side zoomed crop of the changed area: A on the left, B on the right
  public static void Crop(string pa, string pb, string pout, int x0, int y0, int x1, int y1) {
    using (var ba = new Bitmap(pa)) using (var bb = new Bitmap(pb)) {
      int pad = 24, W = Math.Max(ba.Width, bb.Width), H = Math.Max(ba.Height, bb.Height);
      int cx = Math.Max(0, x0 - pad), cy = Math.Max(0, y0 - pad), cw = Math.Min(W, x1 + pad) - cx, ch = Math.Min(H, y1 + pad) - cy;
      int s = Math.Max(1, Math.Min(3, 640 / Math.Max(cw, 1)));
      if (cw * s > 900) s = 1;
      using (var o = new Bitmap(cw * s * 2 + 12, ch * s)) using (var g = Graphics.FromImage(o)) {
        g.Clear(Color.FromArgb(255, 80, 80, 80));
        g.InterpolationMode = System.Drawing.Drawing2D.InterpolationMode.NearestNeighbor;
        g.PixelOffsetMode = System.Drawing.Drawing2D.PixelOffsetMode.Half;
        var src = new Rectangle(cx, cy, cw, ch);
        g.DrawImage(ba, new Rectangle(0, 0, cw * s, ch * s), src, GraphicsUnit.Pixel);
        g.DrawImage(bb, new Rectangle(cw * s + 12, 0, cw * s, ch * s), src, GraphicsUnit.Pixel);
        o.Save(pout, ImageFormat.Png);
      }
    }
  }
}
'@
}
function Get-Meta($dir, $case) { $p = Join-Path $dir "$case\case.json"; if (Test-Path $p) { Get-Content -Raw -Encoding utf8 $p | ConvertFrom-Json } }
function ConvertTo-Html5([string]$s) { [Net.WebUtility]::HtmlEncode($s) }

if (-not $LabelA) { $LabelA = Split-Path $A -Leaf }
if (-not $LabelB) { $LabelB = Split-Path $B -Leaf }
$img = Join-Path $Out 'img'
New-Item -ItemType Directory -Force $img | Out-Null
$caseOrder = (Import-PowerShellDataFile "$PSScriptRoot\cases.psd1").Cases.Name
$cases = @($caseOrder | Where-Object { (Test-Path (Join-Path $A $_)) -or (Test-Path (Join-Path $B $_)) })
$rows = @()
foreach ($c in $cases) {
  $names = @(Get-ChildItem (Join-Path $A $c), (Join-Path $B $c) -Filter *.png -ErrorAction SilentlyContinue | ForEach-Object BaseName | Sort-Object -Unique)
  foreach ($s in $names) {
    $pa = Join-Path $A "$c\$s.png"; $pb = Join-Path $B "$c\$s.png"
    $id = "$c--$s"
    $r = [ordered]@{ Case = $c; Scene = $s; Id = $id; Changed = -1; Pct = 0 }
    if ((Test-Path $pa) -and (Test-Path $pb)) {
      Copy-Item $pa "$img\$id-a.png"; Copy-Item $pb "$img\$id-b.png"
      $d = [VisDiff]::Run($pa, $pb, "$img\$id-d.png", $Tolerance)
      $r.Changed = $d[0]; $r.Pct = [math]::Round(100.0 * $d[0] / $d[5], 3)
      if ($d[0] -gt 0) { [VisDiff]::Crop($pa, $pb, "$img\$id-z.png", $d[1], $d[2], $d[3], $d[4]) }
      else { Remove-Item "$img\$id-d.png", "$img\$id-b.png" }  # the page shows only A for an unchanged scene
    }
    $rows += [pscustomobject]$r
  }
}

$scenes = @($rows.Scene | Sort-Object -Unique)
$sceneOrder = 'toolbox', 'window', 'appmenu', 'urlbar', 'pagecontext', 'tabcontext', 'menubar', 'bmmenu', 'sidebar', 'about-preferences', 'about-addons'
$scenes = @($sceneOrder | Where-Object { $scenes -contains $_ }) + @($scenes | Where-Object { $sceneOrder -notcontains $_ })
$sb = New-Object Text.StringBuilder
$null = $sb.Append(@"
<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><title>CCSS visual check: $(ConvertTo-Html5 $LabelA) vs $(ConvertTo-Html5 $LabelB)</title>
<style>
body{font:14px/1.5 system-ui,'Yu Gothic UI',sans-serif;margin:24px;color:#222;background:#fafafa}
h1{font-size:20px} h2{font-size:16px;margin-top:32px;border-top:1px solid #ccc;padding-top:12px}
table{border-collapse:collapse;background:#fff} td,th{border:1px solid #ccc;padding:4px 8px;text-align:center}
td.same{color:#999} td.diff{background:#ffe1e1;font-weight:600} td.miss{background:#eee;color:#999}
td a{color:inherit} .why{color:#555;font-size:13px;text-align:left;max-width:420px}
.pair{display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px} .pair figure{margin:0} .pair img,.zoom img{width:100%;border:1px solid #bbb;background:#fff}
figcaption{font-size:12px;color:#555} .zoom img{width:auto;max-width:100%} .meta{font-size:12px;color:#555}
.flip{position:relative;display:inline-block;max-width:100%} .flip img{max-width:100%;border:1px solid #bbb} .flip img.b{position:absolute;left:0;top:0;opacity:0} .flip:hover img.b{opacity:1}
</style></head><body>
<h1>CCSS 画面比較:A = $(ConvertTo-Html5 $LabelA) / B = $(ConvertTo-Html5 $LabelB)</h1>
<p class="meta">差分は 1 画素ごとに RGB の差の合計が $Tolerance 以上のものを数えています。赤い所が違う画素です。比較画像の上にマウスを置くと A → B に切り替わります。</p>
<table><tr><th>ケース</th>
"@)
foreach ($s in $scenes) { $null = $sb.Append("<th>$(ConvertTo-Html5 $s)</th>") }
$null = $sb.Append('<th>理由・設定</th></tr>')
foreach ($c in $cases) {
  $ma = Get-Meta $A $c; $mb = Get-Meta $B $c
  $null = $sb.Append("<tr><th>$(ConvertTo-Html5 $c)</th>")
  foreach ($s in $scenes) {
    $r = $rows | Where-Object { $_.Case -eq $c -and $_.Scene -eq $s }
    if (-not $r) { $null = $sb.Append('<td class="miss"></td>') }
    elseif ($r.Changed -lt 0) { $null = $sb.Append('<td class="miss">片方のみ</td>') }
    elseif ($r.Changed -eq 0) { $null = $sb.Append("<td class=""same""><a href=""#$($r.Id)"">同じ</a></td>") }
    else { $null = $sb.Append("<td class=""diff""><a href=""#$($r.Id)"">$($r.Pct)%</a></td>") }
  }
  $why = if ($ma) { $ma.why } elseif ($mb) { $mb.why } else { '' }
  $opts = if ($ma) { ($ma.options -join ', ') } else { '' }
  $null = $sb.Append("<td class=""why"">$(ConvertTo-Html5 $why)<br><small>$(ConvertTo-Html5 $opts)</small></td></tr>")
}
$null = $sb.Append('</table>')
$m1 = $null; foreach ($c in $cases) { $m1 = Get-Meta $A $c; if ($m1) { break } }
$m2 = $null; foreach ($c in $cases) { $m2 = Get-Meta $B $c; if ($m2) { break } }
if ($m1 -and $m2) { $null = $sb.Append("<p class=""meta"">A: Firefox $(ConvertTo-Html5 $m1.firefox), CCSS $(ConvertTo-Html5 $m1.rev) ($(ConvertTo-Html5 $m1.commit)), $(ConvertTo-Html5 $m1.time)<br>B: Firefox $(ConvertTo-Html5 $m2.firefox), CCSS $(ConvertTo-Html5 $m2.rev) ($(ConvertTo-Html5 $m2.commit)), $(ConvertTo-Html5 $m2.time)</p>") }

foreach ($c in $cases) {
  $null = $sb.Append("<h2>$(ConvertTo-Html5 $c)</h2>")
  foreach ($r in ($rows | Where-Object { $_.Case -eq $c })) {
    if ($r.Changed -lt 0) { continue }
    $id = $r.Id
    if ($r.Changed -eq 0) {
      $null = $sb.Append("<details id=""$id""><summary>$(ConvertTo-Html5 $r.Scene):同じ</summary><img src=""img/$id-a.png"" style=""max-width:100%""></details>")
      continue
    }
    $null = $sb.Append(@"
<h3 id="$id">$(ConvertTo-Html5 $r.Scene):$($r.Changed) 画素 ($($r.Pct)%)</h3>
<div class="zoom"><figure><img src="img/$id-z.png"><figcaption>違う範囲の拡大(左 A、右 B)</figcaption></figure></div>
<div class="pair">
<figure><a href="img/$id-a.png"><img src="img/$id-a.png"></a><figcaption>A: $(ConvertTo-Html5 $LabelA)</figcaption></figure>
<figure><a href="img/$id-b.png"><img src="img/$id-b.png"></a><figcaption>B: $(ConvertTo-Html5 $LabelB)</figcaption></figure>
<figure><a href="img/$id-d.png"><img src="img/$id-d.png"></a><figcaption>違う画素(赤)</figcaption></figure>
</div>
<p><span class="flip"><img src="img/$id-a.png"><img class="b" src="img/$id-b.png"></span></p>
"@)
  }
}
$null = $sb.Append('</body></html>')
[IO.File]::WriteAllText((Join-Path $Out 'index.html'), $sb.ToString(), (New-Object Text.UTF8Encoding $false))
$rows | Where-Object { $_.Changed -ne 0 } | Format-Table Case, Scene, Changed, Pct -AutoSize | Out-String
"report: $(Join-Path $Out 'index.html')"
