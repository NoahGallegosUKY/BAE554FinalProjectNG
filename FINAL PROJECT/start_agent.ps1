param([string]$Prompt)
$ErrorActionPreference = 'Stop'
$python = Join-Path $PSScriptRoot '../.venv/Scripts/python.exe'
if (-not (Test-Path $python)) { $python = 'python' }
function Review([string]$Report) {
    & $python (Join-Path $PSScriptRoot 'tools/review_report.py') --request $Report
    if ($LASTEXITCODE -ne 0) { throw "Review failed ($LASTEXITCODE)." }
}
if ($Prompt) { Review $Prompt; return }
Write-Host 'Enter one complete synthetic sample per report. Type /exit to finish. For clarification, resubmit the complete sample.'
while ($true) {
    $report = Read-Host 'Water report'
    if (-not $report -or $report -eq '/exit') { break }
    Review $report
}
