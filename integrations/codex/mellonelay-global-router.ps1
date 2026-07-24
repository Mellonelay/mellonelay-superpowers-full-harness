param(
  [Parameter(Mandatory)]
  [ValidateSet('SessionStart')]
  [string]$Mode
)

$ErrorActionPreference = 'SilentlyContinue'
$raw = [Console]::In.ReadToEnd()
try { $inputEvent = if ($raw) { $raw | ConvertFrom-Json } else { [pscustomobject]@{} } }
catch { $inputEvent = [pscustomobject]@{} }

function Find-ProjectRoot {
  param([string]$Start)
  if (-not $Start -or -not (Test-Path -LiteralPath $Start)) { return $null }
  $item = Get-Item -LiteralPath $Start
  if (-not $item.PSIsContainer) { $item = $item.Directory }
  while ($null -ne $item) {
    if ((Test-Path (Join-Path $item.FullName '.codex')) -or
        (Test-Path (Join-Path $item.FullName 'AGENTS.md')) -or
        (Test-Path (Join-Path $item.FullName 'CODEX_LOW_TOKEN_RULES.md'))) {
      return $item.FullName
    }
    $item = $item.Parent
  }
  return $null
}

function Find-HarnessRoot {
  $liveRoot = 'C:\ChatGPTPlugins\mellonelay-superpowers-full-harness'
  if (Test-Path -LiteralPath (Join-Path $liveRoot '.codex-plugin\plugin.json')) {
    return $liveRoot
  }

  $cacheRoot = Join-Path $HOME '.codex\plugins\cache\mellonelay-harness-dev\mellonelay-superpowers-full-harness'
  if (-not (Test-Path -LiteralPath $cacheRoot)) { return $null }
  Get-ChildItem -LiteralPath $cacheRoot -Directory |
    Sort-Object LastWriteTimeUtc -Descending |
    Select-Object -First 1 -ExpandProperty FullName
}

$projectRoot = Find-ProjectRoot ([string]$inputEvent.cwd)
$harnessRoot = Find-HarnessRoot
$context = @"
GLOBAL MELLONELAY FULL HARNESS RC3 CONTEXT:
- Canonical plugin catalog: 66 deterministic core skills.
- Select the smallest dependency-closed route; do not preload all skills.
- Read the nearest project AGENTS.md and CODEX_LOW_TOKEN_RULES.md.
- Project root detection uses .codex or instruction markers and does not require Git.
- Use repository-knowledge-synthesis and graphify-code-intelligence before broad repository scans.
- Use the codebase-analysis-documentation profile and maintain codebase-analysis-progress.md for multi-chat analysis.
- Use technical-debt-assessment with conservative-code-analysis-cleanup; mutation requires exact approval and code-analysis-progress.md.
- Use project-context-engineering with addy-context-engineering; preserve existing docs and maintain context-engineering-progress.md.
- Use agent-skill-source-governance and agent-skill-evaluation-engineering for skill changes.
- Use second-brain-orchestration only for provenance-aware continuity; memory is not runtime proof.
- Use app-builder-orchestration for the twelve-stage full-stack workflow and regulated profile when required.
Project root: $projectRoot
Harness root: $harnessRoot
"@

@{
  hookSpecificOutput = @{
    hookEventName = 'SessionStart'
    additionalContext = $context
  }
} | ConvertTo-Json -Compress -Depth 8
