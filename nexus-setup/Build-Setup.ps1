$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
. "$PSScriptRoot\BuildSetup.Common.ps1"
$paths = Get-NexusBuildPaths -ProjectRoot $projectRoot -SetupRoot $PSScriptRoot
$desktopProject = $paths.DesktopProject
$setupProject = $paths.SetupProject
$launcherX86 = $paths.LauncherX86
$launcherX64 = $paths.LauncherX64
$setupOutput = $paths.SetupOutput
$finalSetup = $paths.FinalSetup
$nodeSource = (Get-Command node.exe -ErrorAction Stop).Source
$nodeHome = Split-Path -Parent $nodeSource
$pythonSource = (Get-Command python.exe -ErrorAction Stop).Source
$pythonHome = Split-Path -Parent $pythonSource
$godseyeRoot = Join-Path $projectRoot 'third_party\godseye'
$nexusRoot = Join-Path $projectRoot 'nexus-os'
$jarvisWindows = Join-Path $projectRoot 'third_party\OpenJarvis\deploy\windows'
$tempRoot = Join-Path ([System.IO.Path]::GetTempPath()) ('NexusNative-' + [Guid]::NewGuid().ToString('N'))
$payloadRoot = Join-Path $tempRoot 'payload'
$assetsZip = Join-Path $tempRoot 'NexusNativePayload.zip'

dotnet publish $desktopProject -c Release -r win-x86 --self-contained true
if ($LASTEXITCODE -ne 0) { throw 'Falha ao compilar Nexus Desktop x86.' }
dotnet publish $desktopProject -c Release -r win-x64 --self-contained true
if ($LASTEXITCODE -ne 0) { throw 'Falha ao compilar Nexus Desktop x64.' }

New-Item -ItemType Directory -Force -Path $payloadRoot | Out-Null
$modules = Join-Path $payloadRoot 'modules'
$godseye = Join-Path $modules 'godseye'
$nexus = Join-Path $modules 'nexus'
$runtime = Join-Path $payloadRoot 'runtime'
$python = Join-Path $runtime 'python'
$jarvis = Join-Path $modules 'openjarvis'
New-Item -ItemType Directory -Force -Path $godseye,$nexus,$runtime,$python,$jarvis | Out-Null
Copy-Item -LiteralPath (Join-Path $nexusRoot 'index.html') -Destination (Join-Path $nexus 'index.html')
$securityCenterFile = Join-Path $nexus 'security-center.html'
Copy-Item -LiteralPath (Join-Path $nexusRoot 'security-center.html') -Destination $securityCenterFile
$securityText = ConvertTo-WindowsSecurityCenterText ([System.IO.File]::ReadAllText($securityCenterFile))
[System.IO.File]::WriteAllText($securityCenterFile, $securityText, [System.Text.UTF8Encoding]::new($false))
$dashboardFile = Join-Path $nexus 'index.html'
$dashboardText = ConvertTo-WindowsDashboardText ([System.IO.File]::ReadAllText($dashboardFile))
[System.IO.File]::WriteAllText($dashboardFile, $dashboardText, [System.Text.UTF8Encoding]::new($false))
Copy-Item -Path (Join-Path $godseyeRoot 'dist') -Destination $godseye -Recurse
Copy-Item -Path (Join-Path $godseyeRoot 'server') -Destination $godseye -Recurse
Copy-Item -LiteralPath (Join-Path $godseyeRoot 'LICENSE') -Destination (Join-Path $godseye 'LICENSE')
$serverFile = Join-Path $godseye 'server\index.mjs'
$serverText = Set-GodseyeLoopbackBinding ([System.IO.File]::ReadAllText($serverFile))
[System.IO.File]::WriteAllText($serverFile, $serverText, [System.Text.UTF8Encoding]::new($false))
Copy-Item -LiteralPath (Join-Path $projectRoot 'sat_bench.py') -Destination (Join-Path $modules 'sat_bench.py')
$saturnFile = Join-Path $modules 'sat_bench.py'
$saturnText = Disable-SaturnBrowserAutoOpen ([System.IO.File]::ReadAllText($saturnFile))
[System.IO.File]::WriteAllText($saturnFile, $saturnText, [System.Text.UTF8Encoding]::new($false))
Copy-Item -LiteralPath (Join-Path $jarvisWindows 'install.ps1') -Destination (Join-Path $jarvis 'install.ps1')
Copy-Item -LiteralPath (Join-Path $jarvisWindows 'README.md') -Destination (Join-Path $jarvis 'README.md')
Copy-Item -LiteralPath $nodeSource -Destination (Join-Path $runtime 'node.exe')
foreach ($file in @('npm.cmd','npm.ps1')) {
    $source = Join-Path $nodeHome $file
    if (Test-Path -LiteralPath $source) { Copy-Item -LiteralPath $source -Destination (Join-Path $runtime $file) }
}
$npmModules = Join-Path $nodeHome 'node_modules\npm'
if (Test-Path -LiteralPath $npmModules) {
    $runtimeNpm = Join-Path $runtime 'node_modules\npm'
    New-Item -ItemType Directory -Force -Path $runtimeNpm | Out-Null
    Copy-Item -Path (Join-Path $npmModules '*') -Destination $runtimeNpm -Recurse
}
foreach ($file in @('python.exe','python3.dll','python315.dll','python314.dll','python313.dll','python312.dll','python311.dll','python310.dll','vcruntime140.dll','vcruntime140_1.dll','LICENSE.txt')) {
    $source = Join-Path $pythonHome $file
    if (Test-Path -LiteralPath $source) { Copy-Item -LiteralPath $source -Destination (Join-Path $python $file) }
}
foreach ($directory in @('DLLs','Lib')) {
    $source = Join-Path $pythonHome $directory
    if (Test-Path -LiteralPath $source) { Copy-Item -Path $source -Destination $python -Recurse }
}
if (-not (Test-Path -LiteralPath (Join-Path $python 'python.exe'))) { throw 'Python local não encontrado para empacotar Saturn.' }
Compress-Archive -Path (Join-Path $payloadRoot '*') -DestinationPath $assetsZip -CompressionLevel Fastest

try {
    dotnet publish $setupProject -c Release -r win-x86 --self-contained true
    if ($LASTEXITCODE -ne 0) { throw 'Falha ao compilar o instalador x86.' }
    if (-not (Test-Path -LiteralPath $launcherX86) -or -not (Test-Path -LiteralPath $launcherX64) -or -not (Test-Path -LiteralPath $setupOutput)) { throw 'Arquivos de compilação ausentes.' }

    $assembledSetup = Join-Path $tempRoot 'NexusDesktopOS-Security-Setup.exe'
    Write-NexusSetupPackage -SetupOutput $setupOutput -LauncherX86 $launcherX86 -LauncherX64 $launcherX64 -AssetsZip $assetsZip -AssembledSetup $assembledSetup
    Move-NexusSetupWithRetry -AssembledSetup $assembledSetup -FinalSetup $finalSetup
    Write-Host "Setup pronto: $finalSetup"
    Write-Host ('Tamanho: {0:N0} bytes' -f (Get-Item -LiteralPath $finalSetup).Length)
}
finally {
    $resolvedTemp = [System.IO.Path]::GetFullPath($tempRoot)
    $resolvedBase = [System.IO.Path]::GetFullPath([System.IO.Path]::GetTempPath())
    if ($resolvedTemp.StartsWith($resolvedBase, [System.StringComparison]::OrdinalIgnoreCase)) { Remove-Item -LiteralPath $resolvedTemp -Recurse -Force -ErrorAction SilentlyContinue }
}

