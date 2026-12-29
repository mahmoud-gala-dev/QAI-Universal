param([string]$Repository = 'https://github.com/mahmoud-gala-dev/QAI-Universal.git', [string]$Branch = 'qai-v0.2.0', [switch]$ConfirmPublish)
$ErrorActionPreference = 'Stop'
if (-not $ConfirmPublish) { Write-Host 'Review the public repository and source. Run with -ConfirmPublish to create and push a separate branch.'; exit 2 }
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw 'Git for Windows is required: https://git-scm.com/download/win' }
$source = $PSScriptRoot
$stage = Join-Path ([IO.Path]::GetTempPath()) ('qai-publish-' + [guid]::NewGuid().ToString('N'))
function Git-Checked { & git @args; if ($LASTEXITCODE -ne 0) { throw ('Git failed: ' + ($args -join ' ')) } }
Git-Checked clone -- $Repository $stage
Push-Location $stage
try {
 Git-Checked switch -c $Branch
 # Copy only curated package files. No reports from actual projects, credentials or venv.
 $allowed = @('README.md','install.py','install.sh','INSTALL.cmd','INSTALL.ps1','INSTALL-ADVANCED.cmd','UPDATE.cmd','UNINSTALL.cmd','CHECK-ENVIRONMENT.cmd','START-QA.cmd','start-qa.sh','PUBLISH-TO-GITHUB.ps1','PUBLISH-TO-GITHUB.cmd','TEST-ALL.cmd','.gitignore','.github','kit','skills','tests','docs','examples')
 foreach ($name in $allowed) { $item = Join-Path $source $name; if (Test-Path $item) { Copy-Item -LiteralPath $item -Destination $stage -Recurse -Force } }
 Get-ChildItem -Path $stage -Recurse -Directory -Filter '__pycache__' | Remove-Item -Recurse -Force
 # Keep the user-supplied project-specific pilot reference out of public Git; the generic portion remains.
 $private = Join-Path $stage 'kit/references/Developer-QA-Agent-v1.1.md'
 if (Test-Path $private) { $txt = [IO.File]::ReadAllText($private); $a=$txt.IndexOf('## Medmaintain pilot'); $b=$txt.IndexOf('## Final response to the developer'); if ($a -ge 0 -and $b -gt $a) { $txt=$txt.Substring(0,$a)+$txt.Substring($b); [IO.File]::WriteAllText($private,$txt,[Text.UTF8Encoding]::new($false)) } }
 Git-Checked add --all
 Git-Checked status --short
 Git-Checked commit -m 'QAI Universal v0.2.0 tested source and skills'
 Git-Checked push -u origin $Branch
 Write-Host "Pushed branch $Branch. Review and create pull request; main was not merged."
} finally { Pop-Location; Write-Host "Publication working copy: $stage" }
