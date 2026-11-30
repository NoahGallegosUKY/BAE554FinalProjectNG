param([string]$Prompt)
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    $hermesArgs = @('-p', 'water-quality', 'chat', '--cli', '--provider', 'custom', '--base-url', 'http://127.0.0.1:11434/v1', '--model', 'bae554-water:4b', '--toolsets', 'water_quality', '--skills', 'water-quality-report-review', '--max-turns', '6')
    if ($Prompt) { $hermesArgs += @('--query', $Prompt, '--oneshot') }
    & hermes @hermesArgs
    if ($LASTEXITCODE -ne 0) { throw "Hermes exited with code $LASTEXITCODE" }
} finally {
    Pop-Location
}
