<#
    Gera os executáveis usados pelo setup e pela versão portátil.

      - ACNL-Launcher.exe   -> PyInstaller (launcher_py, PySide6/Qt)
      - ACNL-Bootstrap.exe  -> ps2exe (PowerShell, continua como está)

    Saída (por padrão em installer\, ao lado do installer.iss).

    Requer:
      pip install -r launcher_py\requirements.txt
      Install-Module ps2exe -Scope CurrentUser
#>
param(
    [string]$OutputDir,
    [string]$Python = "python"
)

$ErrorActionPreference = 'Stop'

$repo = Split-Path -Parent $PSScriptRoot
if (-not $OutputDir) { $OutputDir = Join-Path $repo 'installer' }

$spec     = Join-Path $repo 'launcher_py\build.spec'
$bootstrap = Join-Path $repo 'installer\ACNL-Bootstrap.ps1'
$icon      = Join-Path $repo 'installer\leaf.ico'

foreach ($p in @($spec, $bootstrap, $icon)) {
    if (-not (Test-Path $p)) { throw "Arquivo nao encontrado: $p" }
}

New-Item -ItemType Directory -Path $OutputDir -Force | Out-Null
$launcherExe  = Join-Path $OutputDir 'ACNL-Launcher.exe'
$bootstrapExe = Join-Path $OutputDir 'ACNL-Bootstrap.exe'
$work = Join-Path $repo 'build\_pyinstaller'
$dist = Join-Path $work 'dist'

if (Test-Path $work) { Remove-Item $work -Recurse -Force }
New-Item -ItemType Directory -Path $work -Force | Out-Null

Write-Output '--- PyInstaller: ACNL-Launcher.exe ---'
# O PyInstaller escreve o progresso no stderr; no Windows PowerShell 5.1 isso
# vira erro fatal com ErrorActionPreference = Stop. Relaxamos só nesta chamada.
$previousEap = $ErrorActionPreference
$ErrorActionPreference = 'Continue'
try {
    & $Python -m PyInstaller --noconfirm --clean --distpath $dist --workpath (Join-Path $work 'build') $spec 2>&1 | Out-String -OutVariable pyinstallerLog | Out-Null
    $pyinstallerCode = $LASTEXITCODE
} finally {
    $ErrorActionPreference = $previousEap
}
if ($pyinstallerCode -ne 0) {
    Write-Output $pyinstallerLog
    throw "PyInstaller falhou (codigo $pyinstallerCode)."
}

$built = Join-Path $dist 'ACNL-Launcher.exe'
if (-not (Test-Path $built)) { throw "PyInstaller nao gerou $built" }
if (Test-Path $launcherExe) { Remove-Item $launcherExe -Force }
Copy-Item $built $launcherExe

Write-Output '--- ps2exe: ACNL-Bootstrap.exe ---'
Import-Module ps2exe -Force

# O ps2exe usa o Windows PowerShell, que precisa de UTF-8 com BOM para acentos
$text = [System.IO.File]::ReadAllText($bootstrap, [System.Text.UTF8Encoding]::new($false))
[System.IO.File]::WriteAllText($bootstrap, $text, [System.Text.UTF8Encoding]::new($true))

if (Test-Path $bootstrapExe) { Remove-Item $bootstrapExe -Force }
Invoke-PS2EXE `
    -inputFile  $bootstrap `
    -outputFile $bootstrapExe `
    -iconFile   $icon `
    -title      'ACNL-Recomp - Dependencias' `
    -description 'Instalador de dependencias do ACNL-Recomp' `
    -company    'ACNL-Recomp' `
    -product    'ACNL-Recomp' `
    -copyright  'Projeto ACNL-Recomp' `
    -version    '3.0.2.0' `
    -x64 -STA -noConsole -DPIAware -supportOS -noConfigFile

Write-Output '--- gerados ---'
Get-Item $launcherExe, $bootstrapExe | Select-Object Name, Length, LastWriteTime | Format-Table -AutoSize
