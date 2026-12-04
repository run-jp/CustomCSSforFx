param(
  [Parameter(Mandatory)][string]$Root,     # folder to rewrite, e.g. current\css
  [switch]$DryRun
)
# Fx143: menu icons are drawn with `content: var(--menuitem-icon)` on `.menu-icon`.
# A relative url() inside a custom property is resolved against the style sheet
# that uses var() (Firefox's own menu.css, chrome://global/...), not the one that
# sets it, so `--menuitem-icon: url("./../../image/x.png")` from userChrome.css
# points to a file that does not exist and the icon disappears.
#
# This script replaces every `--menuitem-icon: <value>;` declaration with a rule
# right after the enclosing rule (same nesting level):
#
#   :is(<selector>) > .menu-icon,
#   :is(<selector>).menu-icon {
#     content: <value>;
#   }
#
# url() in `content` is resolved against the CCSS file. `:is()` is forgiving, so
# selectors that cannot match an element (pseudo-elements) are simply dropped.
# Rule preludes with CSS nesting (`&`) keep working because the new rule sits in
# the same parent. PowerShell only (the Windows VM has no Python).
$ErrorActionPreference = 'Stop'
$utf8 = New-Object System.Text.UTF8Encoding($false)
$declRe = [regex]'(?m)^[ \t]*--menuitem-icon\s*:\s*(?<val>[^;{}]+?)\s*;[ \t]*\r?\n|[ \t]+--menuitem-icon\s*:\s*(?<val>[^;{}]+?)\s*;'  # own line (removed with it), or after another declaration

function Get-Blocks([string]$t) {
  # Returns blocks: @{ Open = index of '{'; Close = index of '}'; Prelude = text before '{' }
  $blocks = New-Object System.Collections.ArrayList
  $script:comments = New-Object System.Collections.ArrayList
  $stack = New-Object System.Collections.Stack
  $preludeStart = 0; $i = 0; $n = $t.Length
  while ($i -lt $n) {
    $c = $t[$i]
    if ($c -eq '/' -and $i + 1 -lt $n -and $t[$i + 1] -eq '*') {
      $e = $t.IndexOf('*/', $i + 2); if ($e -lt 0) { $e = $n - 2 }; [void]$script:comments.Add(@($i, $e + 2)); $i = $e + 2; continue
    }
    if ($c -eq '"' -or $c -eq "'") {
      $j = $i + 1
      while ($j -lt $n -and $t[$j] -ne $c) { if ($t[$j] -eq '\') { $j++ }; $j++ }
      $i = $j + 1; continue
    }
    if ($c -eq '{') {
      $stack.Push(@{ Open = $i; Prelude = $t.Substring($preludeStart, $i - $preludeStart) })
      $preludeStart = $i + 1
    } elseif ($c -eq '}') {
      $b = $stack.Pop(); $b.Close = $i; [void]$blocks.Add($b)
      $preludeStart = $i + 1
    } elseif ($c -eq ';') {
      $preludeStart = $i + 1
    }
    $i++
  }
  return $blocks
}

$files = 0; $decls = 0
foreach ($f in Get-ChildItem -Recurse -File -Filter *.css $Root) {
  $t = [IO.File]::ReadAllText($f.FullName)
  if ($t -notmatch '--menuitem-icon') { continue }
  $nl = if ($t.Contains("`r`n")) { "`r`n" } else { "`n" }
  $blocks = Get-Blocks $t
  # collect edits: remove the declaration, insert a rule after the block's '}'
  $edits = New-Object System.Collections.ArrayList
  foreach ($m in $declRe.Matches($t)) {
    if ($script:comments | Where-Object { $_[0] -le $m.Index -and $_[1] -gt $m.Index }) { continue }  # commented out: leave as is
    $inner = $blocks | Where-Object { $_.Open -lt $m.Index -and $_.Close -gt $m.Index } | Sort-Object { $_.Open } | Select-Object -Last 1
    if (-not $inner) { throw "$($f.FullName): --menuitem-icon outside a rule at $($m.Index)" }
    $sel = ([regex]::Replace($inner.Prelude, '/\*.*?\*/', '', 'Singleline')).Trim()
    if ($sel.StartsWith('@')) { throw "$($f.FullName): --menuitem-icon directly inside $sel" }
    $sel = ($sel -split '\r?\n' | ForEach-Object { $_.Trim() }) -join ' '
    # indentation of the rule = indentation of the line holding '{'
    $lineStart = $t.LastIndexOf("`n", [Math]::Max($inner.Open - 1, 0)) + 1
    $ind = [regex]::Match($t.Substring($lineStart), '^[ \t]*').Value
    $rule = "$nl${ind}:is($sel) > .menu-icon,$nl${ind}:is($sel).menu-icon {$nl${ind}  content: $($m.Groups['val'].Value);$nl${ind}}"
    [void]$edits.Add(@{ At = $m.Index; Len = $m.Length; Text = '' })
    [void]$edits.Add(@{ At = $inner.Close + 1; Len = 0; Text = $rule; Block = $inner.Close })
    $decls++
  }
  # several declarations in one block: keep their rules in source order after that block
  $sb = New-Object System.Text.StringBuilder $t
  foreach ($e in ($edits | Sort-Object @{ Expression = { $_.At }; Descending = $true }, @{ Expression = { $edits.IndexOf($_) }; Descending = $true })) {
    [void]$sb.Remove($e.At, $e.Len); [void]$sb.Insert($e.At, $e.Text)
  }
  if (-not $DryRun) { [IO.File]::WriteAllText($f.FullName, $sb.ToString(), $utf8) }
  $files++
}
"$decls declarations in $files files"
