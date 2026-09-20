param(
  [Parameter(Mandatory=$false)]
  [string]$Target = ".",

  [Parameter(Mandatory=$true)]
  [ValidateSet("claude", "codex", "pi")]
  [string]$Agent
)

$Root = Split-Path -Parent $PSScriptRoot
New-Item -ItemType Directory -Force -Path $Target | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $Target "docs\intent\feature-intents") | Out-Null
Copy-Item -Force (Join-Path $Root "shared\templates\intent-log.md") (Join-Path $Target "docs\intent\intent-log.md")

if ($Agent -eq "claude") {
  New-Item -ItemType Directory -Force -Path (Join-Path $Target ".claude\skills") | Out-Null
  Copy-Item -Recurse -Force (Join-Path $Root "claude-code\.claude\skills\*") (Join-Path $Target ".claude\skills")
  Copy-Item -Force (Join-Path $Root "claude-code\CLAUDE.md") (Join-Path $Target "CLAUDE.md")
}
elseif ($Agent -eq "codex") {
  New-Item -ItemType Directory -Force -Path (Join-Path $Target ".agents\skills") | Out-Null
  Copy-Item -Recurse -Force (Join-Path $Root "codex\.agents\skills\*") (Join-Path $Target ".agents\skills")
  Copy-Item -Force (Join-Path $Root "codex\AGENTS.md") (Join-Path $Target "AGENTS.md")
}
elseif ($Agent -eq "pi") {
  New-Item -ItemType Directory -Force -Path (Join-Path $Target ".pi\skills") | Out-Null
  New-Item -ItemType Directory -Force -Path (Join-Path $Target ".agents\skills") | Out-Null
  Copy-Item -Recurse -Force (Join-Path $Root "pi\.pi\skills\*") (Join-Path $Target ".pi\skills")
  Copy-Item -Recurse -Force (Join-Path $Root "pi\.agents\skills\*") (Join-Path $Target ".agents\skills")
  Copy-Item -Force (Join-Path $Root "pi\PI.md") (Join-Path $Target "PI.md")
}

Write-Host "Installed intent skillset for $Agent into $Target"
