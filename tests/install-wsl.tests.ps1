# Run with pwsh -NoProfile -File tests/install-wsl.tests.ps1, without elevation.
$ErrorActionPreference = 'Stop'
$source = Get-Content -Raw (Join-Path $PSScriptRoot '../install-wsl.ps1')
$ast = [scriptblock]::Create($source).Ast
$find = $ast.Find({param($n) $n -is [Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -eq 'Find-Ubuntu2'}, $true)
. ([scriptblock]::Create($find.Extent.Text))
$rows = @('* Ubuntu  Running  1', '  Ubuntu-22.04  Stopped  2', '  Ubuntu-24.04  Stopped  2')
if ((Find-Ubuntu2 $rows) -ne 'Ubuntu-24.04') { throw 'Wrong preference' }
if (Find-Ubuntu2 @($rows[0], 'Ubuntu-24.04-copy Running 2')) { throw 'WSL1 or custom name selected' }
$wide = [string]::Join([string][char]0, '* Ubuntu   Running  2'.ToCharArray())
if ((Find-Ubuntu2 @($wide)) -ne 'Ubuntu') { throw 'UTF16 output handling' }
$payload = $ast.Find({param($n) $n -is [Management.Automation.Language.AssignmentStatementAst] -and $n.Left.Extent.Text -eq '$linuxSetup'}, $true).Right.Expression.Value
if (!$payload.StartsWith('set -Eeuo pipefail')) { throw 'Missing payload' }
if (Get-Command bash -ErrorAction SilentlyContinue) {
    $payload.Replace([string][char]13,'') | bash -n
    if ($LASTEXITCODE) { throw 'Bash syntax error' }
}
Write-Host 'PowerShell parser, WSL selection and payload checks passed.'
