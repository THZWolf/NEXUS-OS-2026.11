# BuildSetup.Common.ps1
# Side-effect-free helpers consumed by Build-Setup.ps1. Dot-source it:
#   . "$PSScriptRoot\BuildSetup.Common.ps1"
# Transform bodies below are sliced verbatim from the original inline
# logic so every literal (including accents) stays byte-identical.

function Get-NexusBuildPaths {
    param(
        [Parameter(Mandatory = $true)][string]$ProjectRoot,
        [Parameter(Mandatory = $true)][string]$SetupRoot
    )
    [pscustomobject]@{
        DesktopProject = Join-Path $ProjectRoot 'nexus-desktop\NexusDesktop.csproj'
        SetupProject = Join-Path $SetupRoot 'NexusSetup.csproj'
        LauncherX86 = Join-Path $ProjectRoot 'nexus-desktop\bin\Release\net10.0-windows\win-x86\publish\NexusDesktop.exe'
        LauncherX64 = Join-Path $ProjectRoot 'nexus-desktop\bin\Release\net10.0-windows\win-x64\publish\NexusDesktop.exe'
        SetupOutput = Join-Path $SetupRoot 'bin\Release\net10.0-windows\win-x86\publish\NexusDesktopOS-Setup.exe'
        FinalSetup = Join-Path $SetupRoot 'NexusDesktopOS-Security-Setup-2026.10.exe'
    }
}

function ConvertTo-WindowsSecurityCenterText {
    # Windows edition wording for security-center.html.
    param(
        [Parameter(Mandatory = $true)][AllowEmptyString()][string]$Text
    )
    $securityText = $Text
    $securityText = [regex]::Replace($securityText, 'DEBIAN[^<]*XFCE[^<]*AMD64', 'WINDOWS NATIVE APP')
    $securityText = $securityText.Replace("'instalado'", "'Linux / ISO'")
    $securityText = $securityText.Replace('no sistema:', 'na edicao Linux:')
    $securityText = [regex]::Replace($securityText, "O daemon i2pd[^']*", 'Linux edition only; this Windows app does not install or start i2pd')
    $securityText = [regex]::Replace($securityText, "O pacote[^']*", 'Linux edition only; this Windows app does not install or start DNSCrypt Proxy')
    $securityText = [regex]::Replace($securityText, "Pacote tor[^']*", 'Tor is optional in Linux; this Windows app does not change network routing')
    $securityText = [regex]::Replace($securityText, '(?s)<div class="callout">.*?</div>', '<div class="callout">Catalogo de ferramentas Linux: itens marcados Linux / ISO nao sao instalados no Windows. Este app executa Godseye e Saturn localmente e oferece configuracao opcional do OpenJarvis. Use ferramentas de avaliacao somente em sistemas proprios ou autorizados.</div>')
    return $securityText
}

function ConvertTo-WindowsDashboardText {
    # Windows edition wording for the dashboard index.html.
    param(
        [Parameter(Mandatory = $true)][AllowEmptyString()][string]$Text
    )
    $dashboardText = $Text
    $dashboardText = $dashboardText.Replace('DEBIAN LIVE · INSTALLABLE', 'WINDOWS NATIVO · LOCAL')
    $dashboardText = $dashboardText.Replace('DEBIAN LIVE', 'WINDOWS NATIVO')
    $dashboardText = $dashboardText.Replace('https://github.com/open-jarvis/OpenJarvis', 'nexus://openjarvis')
    $dashboardText = $dashboardText.Replace('Inicialize pelo USB para testar ou instale o desktop completo no computador. A instalação pelo Debian Live Installer pede confirmação antes de alterar o disco.', 'Abra as ferramentas diretamente no Windows pelos atalhos desta área. Não é necessária máquina virtual nem Hyper-V.')
    return $dashboardText
}

function Set-GodseyeLoopbackBinding {
    # Restrict the bundled Godseye server to 127.0.0.1 (throws if not applied).
    param(
        [Parameter(Mandatory = $true)][AllowEmptyString()][string]$Text
    )
    $serverText = $Text
    $serverText = $serverText.Replace('server.listen(PORT, () => {', "server.listen(PORT, '127.0.0.1', () => {")
    if (-not $serverText.Contains("server.listen(PORT, '127.0.0.1', () => {")) { throw 'Não foi possível restringir o Godseye ao loopback.' }
    return $serverText
}

function Disable-SaturnBrowserAutoOpen {
    # Stop Saturn from opening a browser tab (throws if not applied).
    param(
        [Parameter(Mandatory = $true)][AllowEmptyString()][string]$Text
    )
    $saturnText = $Text
    $saturnText = $saturnText.Replace('    threading.Timer(0.8, lambda: webbrowser.open(url)).start()', '    # Nexus Desktop opens the panel in its embedded WebView2.')
    if ($saturnText.Contains('threading.Timer(0.8, lambda: webbrowser.open(url)).start()')) { throw 'NÃ£o foi possÃ­vel desativar a abertura externa do Saturn.' }
    return $saturnText
}

function Write-NexusSetupPackage {
    # Append the x86/x64 launchers and the asset payload to the setup
    # executable, then write the NEXUSPKG length trailer.
    param(
        [Parameter(Mandatory = $true)][string]$SetupOutput,
        [Parameter(Mandatory = $true)][string]$LauncherX86,
        [Parameter(Mandatory = $true)][string]$LauncherX64,
        [Parameter(Mandatory = $true)][string]$AssetsZip,
        [Parameter(Mandatory = $true)][string]$AssembledSetup
    )
        Copy-Item -LiteralPath $setupOutput -Destination $assembledSetup -Force
        $x86Stream = [System.IO.File]::OpenRead($launcherX86)
        $x64Stream = [System.IO.File]::OpenRead($launcherX64)
        $assetsStream = [System.IO.File]::OpenRead($assetsZip)
        $outputStream = [System.IO.File]::Open($assembledSetup, [System.IO.FileMode]::Append, [System.IO.FileAccess]::Write, [System.IO.FileShare]::None)
        $x86Length = $x86Stream.Length
        $x64Length = $x64Stream.Length
        $assetsLength = $assetsStream.Length
        try {
            $x86Stream.CopyTo($outputStream, 1MB)
            $x64Stream.CopyTo($outputStream, 1MB)
            $assetsStream.CopyTo($outputStream, 4MB)
            $outputStream.Write([BitConverter]::GetBytes([UInt64]$x86Length), 0, 8)
            $outputStream.Write([BitConverter]::GetBytes([UInt64]$x64Length), 0, 8)
            $outputStream.Write([BitConverter]::GetBytes([UInt64]$assetsLength), 0, 8)
            $signature = [System.Text.Encoding]::ASCII.GetBytes('NEXUSPKG')
            $outputStream.Write($signature, 0, $signature.Length)
        }
        finally { $x86Stream.Dispose(); $x64Stream.Dispose(); $assetsStream.Dispose(); $outputStream.Dispose() }
}

function Move-NexusSetupWithRetry {
    # Publishing tools may hold the setup file briefly; retry the move.
    param(
        [Parameter(Mandatory = $true)][string]$AssembledSetup,
        [Parameter(Mandatory = $true)][string]$FinalSetup
    )
        $published = $false
        for ($attempt = 0; $attempt -lt 20 -and -not $published; $attempt++) {
            try { Move-Item -LiteralPath $assembledSetup -Destination $finalSetup -Force; $published = $true }
            catch [System.IO.IOException] { if ($attempt -eq 19) { throw }; Start-Sleep -Seconds 1 }
        }
}
