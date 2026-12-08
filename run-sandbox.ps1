param(
    [Parameter(Mandatory = $true)]
    [string]$ProjectRoot
)
$ErrorActionPreference = 'Stop'
$python = Join-Path $ProjectRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
    throw "The original NETRA model environment was not found: $python"
}
& $python -B (Join-Path $PSScriptRoot 'apps\netra_sandbox\sandbox.py') $ProjectRoot
exit $LASTEXITCODE
