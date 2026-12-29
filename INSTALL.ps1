param([string]$Project = (Get-Location).Path)
$ErrorActionPreference = 'Stop'
if (Get-Command py -ErrorAction SilentlyContinue) { & py -3 "$PSScriptRoot/install.py" --project $Project } else { & python "$PSScriptRoot/install.py" --project $Project }
exit $LASTEXITCODE
