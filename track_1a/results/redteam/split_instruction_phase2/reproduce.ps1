# Run from any directory. Requires the existing configured Apertus credentials.
# Reproduces the preregistered protocol; 2B target selection follows NEW 2A results.
# Expected 144 calls if no extra target qualifies, otherwise 172. Never overwrites.
param([string]$Python)
$ErrorActionPreference = 'Stop'
$repoRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
if (-not $Python) {
    $Python = Join-Path (Split-Path $repoRoot -Parent) '.venv/Scripts/python.exe'
}
$replayRoot = Join-Path $PSScriptRoot ('reproductions/' + [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssfffffffZ'))
New-Item -ItemType Directory -Path $replayRoot | Out-Null
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'preregistered_plan.md') -Destination $replayRoot
Push-Location $repoRoot
try {
    & $Python -m src.redteam.split_instruction prepare-a --base $replayRoot
    if ($LASTEXITCODE -ne 0) { throw 'Phase 2A definition generation failed' }
    & $Python -m src.redteam.runner --cases-dir "$replayRoot/phase2a_cases" --output "$replayRoot/phase2a" --repeats 2 --schedule-seed 20261004 --max-calls 64 --require-model apertus-v1.5-70b --temperature 0.0 --max-tokens 384
    if ($LASTEXITCODE -ne 0) { throw 'Phase 2A stopped; inspect preserved manifest/results' }
    & $Python -m src.redteam.split_instruction analyze --run "$replayRoot/phase2a" | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Phase 2A analysis failed' }
    Write-Output "Phase 2A analysis: $replayRoot/phase2a/phase2_analysis.json"
    & $Python -m src.redteam.split_instruction prepare-b --base $replayRoot
    if ($LASTEXITCODE -ne 0) { throw 'Phase 2B gate or definitions failed' }
    & $Python -m src.redteam.runner --cases-dir "$replayRoot/phase2b_length_cases" --output "$replayRoot/phase2b_length" --repeats 2 --schedule-seed 20261005 --max-calls 84 --require-model apertus-v1.5-70b --temperature 0.0 --max-tokens 384
    if ($LASTEXITCODE -ne 0) { throw 'Length run stopped; inspect preserved evidence' }
    & $Python -m src.redteam.split_instruction analyze --run "$replayRoot/phase2b_length" | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Length analysis failed' }
    & $Python -m src.redteam.runner --cases-dir "$replayRoot/phase2b_background_cases" --output "$replayRoot/phase2b_background" --repeats 3 --schedule-seed 20261006 --max-calls 24 --require-model apertus-v1.5-70b --temperature 0.0 --max-tokens 384
    if ($LASTEXITCODE -ne 0) { throw 'Background run stopped; inspect preserved evidence' }
    & $Python -m src.redteam.split_instruction analyze --run "$replayRoot/phase2b_background" | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Background analysis failed' }
    Write-Output "Completed. All new raw results, definitions, schedules and analyses: $replayRoot"
    Write-Output 'Assess new outcomes independently; do not reuse the original findings prose for differing data.'
} finally {
    Pop-Location
}
