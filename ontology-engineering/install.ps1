param(
  [string]$ProjectRoot = (Get-Location).Path,
  [ValidateSet("Both","Claude","Codex")]
  [string]$Target = "Both"
)

$ErrorActionPreference = "Stop"
$Source = Join-Path $PSScriptRoot "skills\ontology-engineer"

function Install-Skill([string]$Destination) {
  if (Test-Path $Destination) { Remove-Item -Recurse -Force $Destination }
  New-Item -ItemType Directory -Force -Path (Split-Path $Destination) | Out-Null
  Copy-Item -Recurse -Force $Source $Destination
  Write-Host "Installed ontology-engineer -> $Destination"
}

if ($Target -eq "Both" -or $Target -eq "Claude") {
  Install-Skill (Join-Path $ProjectRoot ".claude\skills\ontology-engineer")
}
if ($Target -eq "Both" -or $Target -eq "Codex") {
  Install-Skill (Join-Path $ProjectRoot ".agents\skills\ontology-engineer")
}
