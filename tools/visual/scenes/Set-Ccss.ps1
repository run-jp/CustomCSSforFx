param(
  [string]$Rev = 'master',
  [string[]]$Enable = @(),
  [string[]]$Disable = @(),
  [string]$Profile = ''
)
. $PSScriptRoot\Common.ps1
# Exports current/ of the repo at $Rev into $Profile\chrome and toggles @import lines in userChrome.css.
$env:Path += ';C:\Program Files\Git\cmd'
$repo = $Repo
if (-not $Profile) { $Profile = Join-Path $Work 'profiles\fx141' }
$chrome = Join-Path $Profile 'chrome'
if (Test-Path $chrome) { Remove-Item -Recurse -Force $chrome }
$tmp = Join-Path $env:TEMP "ccss-export-$PID"
if (Test-Path $tmp) { Remove-Item -Recurse -Force $tmp }
New-Item -ItemType Directory -Force $tmp | Out-Null
$tarFile = Join-Path $tmp 'c.tar'
git -C $repo archive --format=tar -o $tarFile $Rev current
tar -xf $tarFile -C $tmp
Move-Item (Join-Path $tmp 'current') $chrome
Remove-Item -Recurse -Force $tmp
$uc = Join-Path $chrome 'userChrome.css'
$text = [IO.File]::ReadAllText($uc)
foreach ($n in $Enable) {
  $pat = '/\* (@import "\./css/[^"]*/' + [regex]::Escape($n) + '\.css";)'
  $c = [regex]::Matches($text, $pat).Count
  $text = [regex]::Replace($text, $pat, '$1')
  "enable $n : $c"
}
foreach ($n in $Disable) {
  $pat = '(?m)^(@import "\./css/[^"]*/' + [regex]::Escape($n) + '\.css";)'
  $c = [regex]::Matches($text, $pat).Count
  $text = [regex]::Replace($text, $pat, '/* $1')
  "disable $n : $c"
}
[IO.File]::WriteAllText($uc, $text)
"rev: $(git -C $repo rev-parse --short $Rev)"
