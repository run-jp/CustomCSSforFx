# Shared settings for the scene scripts (dot-source it; Start-Fx.ps1 does).
#   $Work  : the VM work folder with fx<version>\ and profiles\ (CCSS_WORK, default C:\ClaudeCodeWork)
#   $Repo  : this repository (CustomCSSforFx), found from this file's location
#   $Shots : where screenshots go (CCSS_SHOTS, default $Work\shots). Never inside the repository:
#            screenshots, profiles and reports are not committed (procedure 3.5.1).
$Work = if ($env:CCSS_WORK) { $env:CCSS_WORK } else { 'C:\ClaudeCodeWork' }
$Repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..\..')).Path
$Shots = if ($env:CCSS_SHOTS) { $env:CCSS_SHOTS } else { Join-Path $Work 'shots' }
function Assert-OutsideRepo([string]$Path) {
  $full = [IO.Path]::GetFullPath($Path).TrimEnd('\') + '\'
  if ($full.StartsWith($Repo.TrimEnd('\') + '\', [StringComparison]::OrdinalIgnoreCase)) {
    throw "output folder $Path is inside the repository ($Repo); screenshots must stay outside it"
  }
}
Assert-OutsideRepo $Shots
New-Item -ItemType Directory -Force $Shots | Out-Null
