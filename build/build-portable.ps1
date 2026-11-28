<#
    Monta a versao portatil (sem instalador) e gera o ZIP.

    Antes de rodar:
      1. pip install -r launcher_py\requirements.txt
      2. build\build-launcher.ps1  (PyInstaller gera o launcher; ps2exe gera o bootstrap)
      3. (opcional) coloque 3dsrecomp.exe em installer\ para habilitar a recompilacao

    Saida:
      dist\ACNL-Portable-3.0.1\        (pasta pronta para usar)
      dist\ACNL-Portable-3.0.1.zip
#>
param(
    [string]$OutputDir
)

$ErrorActionPreference = 'Stop'

$repo = Split-Path -Parent $PSScriptRoot
if (-not $OutputDir) { $OutputDir = Join-Path $repo 'dist' }

$staging = Join-Path $OutputDir 'ACNL-Portable-3.0.1'
$zip     = Join-Path $OutputDir 'ACNL-Portable-3.0.1.zip'

$obrigatorios = @(
    (Join-Path $repo 'installer\ACNL-Launcher.exe'),
    (Join-Path $repo 'installer\ACNL-Bootstrap.exe'),
    (Join-Path $repo 'installer\leaf.ico')
)
foreach ($f in $obrigatorios) {
    if (-not (Test-Path $f)) {
        throw "Arquivo nao encontrado: $f`nRode build\build-launcher.ps1 primeiro."
    }
}

$recomp = Join-Path $repo 'installer\3dsrecomp.exe'
if (-not (Test-Path $recomp)) {
    Write-Warning '3dsrecomp.exe nao encontrado: a versao portatil sera gerada sem ele. Copie-o para installer\ para habilitar a recompilacao.'
}

if (Test-Path $staging) { Remove-Item $staging -Recurse -Force }
New-Item -ItemType Directory -Path $staging -Force | Out-Null
New-Item -ItemType Directory -Path (Join-Path $staging 'game-data') | Out-Null
New-Item -ItemType Directory -Path (Join-Path $staging 'output') | Out-Null

Copy-Item (Join-Path $repo 'installer\ACNL-Launcher.exe')  $staging
Copy-Item (Join-Path $repo 'installer\ACNL-Bootstrap.exe') $staging
if (Test-Path $recomp) { Copy-Item $recomp $staging }
Copy-Item (Join-Path $repo 'installer\leaf.ico')           $staging
Copy-Item (Join-Path $repo 'launcher\launcher_config.json') $staging
New-Item -ItemType File -Path (Join-Path $staging 'portable.flag') -Force | Out-Null
Copy-Item (Join-Path $repo 'portable\INICIAR.cmd')              $staging
Copy-Item (Join-Path $repo 'portable\ATUALIZAR-DEPENDENCIAS.cmd') $staging
Copy-Item (Join-Path $repo 'docs\LEIA-ME.txt')              $staging
Copy-Item (Join-Path $repo 'README.md')                     $staging
Copy-Item (Join-Path $repo 'THIRD-PARTY-NOTICES.txt')       $staging

if (Test-Path $zip) { Remove-Item $zip -Force }
Compress-Archive -Path $staging -DestinationPath $zip -CompressionLevel Optimal

Write-Output '--- gerados ---'
Get-Item $staging, $zip | Select-Object FullName, Length, LastWriteTime | Format-Table -AutoSize
