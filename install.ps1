# Pass double-dash host flags unchanged on Windows PowerShell 5.1 and PowerShell 7.
$ErrorActionPreference = 'Stop'
$arguments = @($args)
if ($arguments.Count -ge 2 -and $arguments[0] -eq '-Target') {
    $arguments = @($arguments | Select-Object -Skip 1)
}
if ($arguments.Count -eq 3 -and $arguments[1] -eq '-Project') {
    $arguments = @($arguments[0], $arguments[2])
}
& (Join-Path $PSScriptRoot 'install.cmd') @arguments
exit $LASTEXITCODE
