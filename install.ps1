param([string]$Target = '')
$ErrorActionPreference = 'Stop'
if ($Target) { & (Join-Path $PSScriptRoot 'install.cmd') $Target } else { & (Join-Path $PSScriptRoot 'install.cmd') }
exit $LASTEXITCODE
