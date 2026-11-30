# Run after creating the water-quality profile with:
# hermes profile create water-quality --no-alias --no-credentials --no-skills
$ErrorActionPreference = 'Stop'
$profileRoot = Join-Path $env:LOCALAPPDATA 'hermes/profiles/water-quality'
if (-not (Test-Path -LiteralPath $profileRoot)) { throw 'Create the water-quality Hermes profile first (see this script header).' }
$skillTarget = Join-Path $profileRoot 'skills/water-quality-report-review'
$pluginTarget = Join-Path $profileRoot 'plugins/water-quality-checker'
New-Item -ItemType Directory -Path $skillTarget, $pluginTarget -Force | Out-Null
Copy-Item -Path (Join-Path $PSScriptRoot 'skill/*') -Destination $skillTarget -Recurse -Force
Copy-Item -Path (Join-Path $PSScriptRoot 'tools/hermes_plugin/*.py') -Destination $pluginTarget -Force
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'tools/hermes_plugin/plugin.yaml') -Destination $pluginTarget -Force
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'skill/scripts/check_water.py') -Destination $pluginTarget -Force
$configTarget = Join-Path $profileRoot 'config.yaml'
if (Test-Path -LiteralPath $configTarget) {
    Copy-Item -LiteralPath $configTarget -Destination ($configTarget + '.backup-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
}
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'config/hermes-config.yaml') -Destination $configTarget -Force
& ollama create 'bae554-water:4b' -f (Join-Path $PSScriptRoot 'config/Modelfile')
if ($LASTEXITCODE -ne 0) { throw 'Ollama model setup failed.' }
Write-Output 'Installed skill, direct checking tool, and local model configuration for water-quality.'
