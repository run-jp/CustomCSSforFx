param(
  [Parameter(Mandatory)][string]$Fx,      # 142 -> $Root\fx142\firefox.exe
  [Parameter(Mandatory)][string]$Rev,     # any git rev: master, a tag, 14e12f0 (upstream)
  [string]$Label = '',                    # folder name part; default: the rev
  [string[]]$Cases = @(),                 # default: every case in cases.psd1
  [string]$Root = 'C:\ClaudeCodeWork',
  [string]$Out = '',
  [int]$TimeoutSec = 300
)
# Captures every case for one Firefox version and one CCSS revision.
# Each case runs in its own PowerShell process (a hung Marionette call cannot stall the whole run).
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\lib.ps1"
if (-not $Label) { $Label = $Rev -replace '[^\w.-]', '_' }
if (-not $Out) { $Out = Join-Path $Root "visual\fx$Fx-$Label" }
# screenshots and reports are never written inside the repository (procedure 3.5.1)
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path.TrimEnd('\') + '\'
if (([IO.Path]::GetFullPath($Out).TrimEnd('\') + '\').StartsWith($repoRoot, [StringComparison]::OrdinalIgnoreCase)) { throw "-Out $Out is inside the repository; write screenshots and reports outside it" }
$all = (Import-PowerShellDataFile "$PSScriptRoot\cases.psd1").Cases.Name
$Cases = @($Cases | ForEach-Object { $_ -split ',' } | Where-Object { $_ })  # -File passes "a,b" as one string
if (-not $Cases) { $Cases = $all }
New-Item -ItemType Directory -Force $Out | Out-Null
$start = Get-Date
foreach ($c in $Cases) {
  if ($all -notcontains $c) { throw "unknown case $c" }
  for ($try = 1; $try -le 2; $try++) {
    $log = Join-Path $Out "$c.log"
    $p = Start-Process powershell -PassThru -WindowStyle Hidden -RedirectStandardOutput $log -RedirectStandardError "$log.err" -ArgumentList @(
      '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "$PSScriptRoot\Shoot-Case.ps1",
      '-Case', $c, '-Rev', $Rev, '-Fx', $Fx, '-OutDir', (Join-Path $Out $c), '-Root', $Root)
    if (-not $p.WaitForExit($TimeoutSec * 1000)) { $p.Kill(); Stop-Fx; "[$c] timed out (try $try)"; continue }
    $last = (Get-Content $log -ErrorAction SilentlyContinue | Select-Object -Last 1)
    "[$c] $last"
    if ($last -like 'case * done*') { break }
    Get-Content "$log.err" -ErrorAction SilentlyContinue | Select-Object -First 5
  }
}
Stop-Fx
"done in $([int]((Get-Date) - $start).TotalSeconds) s -> $Out"
