param(
    [string]$TargetDir = (Join-Path $env:USERPROFILE ".gemini\config\skills\antigravity-designer")
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path

New-Item -ItemType Directory -Force -Path $TargetDir | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $TargetDir "scripts") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $TargetDir "references") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $TargetDir "examples") | Out-Null

Copy-Item -Force (Join-Path $RepoRoot "SKILL.md") (Join-Path $TargetDir "SKILL.md")
Copy-Item -Force (Join-Path $RepoRoot "references\*.md") (Join-Path $TargetDir "references")
Copy-Item -Force (Join-Path $RepoRoot "examples\*.md") (Join-Path $TargetDir "examples")

$ScriptFiles = @("design_kit.py", "design_prompts.py")
foreach ($file in $ScriptFiles) {
    Copy-Item -Force (Join-Path $RepoRoot "scripts\$file") (Join-Path $TargetDir "scripts\$file")
}

$PyCache = Join-Path $TargetDir "scripts\__pycache__"
if (Test-Path $PyCache) { Remove-Item -Recurse -Force $PyCache }

Write-Output "installed_skill=$TargetDir"
python -B (Join-Path $TargetDir "scripts\design_kit.py") --help | Out-Null
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Write-Output "design_kit=ok"
