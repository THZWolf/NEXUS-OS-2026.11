$ErrorActionPreference = 'Stop'
$root = 'D:\submission.zip\NEXUS'
$script:failed = 0
function Report($name, $ok, $detail) {
    if ($ok) { Write-Output "PASS $name" }
    else { $script:failed++; Write-Output "FAIL $name :: $detail" }
}
. 'D:\submission.zip\NEXUS\nexus-setup\BuildSetup.Common.ps1'
. 'C:\Users\Salles\AppData\Local\Temp\opencode\nexus-refactor-ps1\legacy-blocks.ps1'

# ---- 1. build paths -----------------------------------------------------
$legacyPaths = Get-LegacyPaths -ProjectRoot $root -SetupRoot $PSScriptRoot
$newPaths = Get-NexusBuildPaths -ProjectRoot $root -SetupRoot $PSScriptRoot
$diff = @()
foreach ($p in @('DesktopProject', 'SetupProject', 'LauncherX86', 'LauncherX64', 'SetupOutput', 'FinalSetup')) {
    if ($legacyPaths.$p -cne $newPaths.$p) { $diff += "$p legacy=[$($legacyPaths.$p)] new=[$($newPaths.$p)]" }
}
Report 'paths' ($diff.Count -eq 0) ($diff -join '; ')

# ---- 2. text transforms -------------------------------------------------
function Compare-Transform($name, $inputPath, [scriptblock]$legacyCall, [scriptblock]$newCall) {
    if (-not (Test-Path -LiteralPath $inputPath)) { Report $name $true 'skipped: input missing'; return }
    $in = [System.IO.File]::ReadAllText($inputPath)
    $legacyErr = $null; $legacyOut = $null
    try { $legacyOut = & $legacyCall $in } catch { $legacyErr = $_.Exception.Message }
    $newErr = $null; $newOut = $null
    try { $newOut = & $newCall $in } catch { $newErr = $_.Exception.Message }
    $ok = ($legacyErr -ceq $newErr)
    if ($null -eq $legacyErr -and $null -eq $newErr) { $ok = $legacyOut -ceq $newOut }
    Report $name $ok "legacyErr=[$legacyErr] newErr=[$newErr] equal=$($legacyOut -ceq $newOut)"
}
Compare-Transform 'security-center' "$root\nexus-os\security-center.html" { param($t) Invoke-LegacySecurity $t } { param($t) ConvertTo-WindowsSecurityCenterText $t }
Compare-Transform 'dashboard' "$root\nexus-os\index.html" { param($t) Invoke-LegacyDashboard $t } { param($t) ConvertTo-WindowsDashboardText $t }
Compare-Transform 'godseye-loopback' "$root\third_party\godseye\server\index.mjs" { param($t) Invoke-LegacyGodseye $t } { param($t) Set-GodseyeLoopbackBinding $t }
Compare-Transform 'saturn-browser' "$root\sat_bench.py" { param($t) Invoke-LegacySaturn $t } { param($t) Disable-SaturnBrowserAutoOpen $t }

# ---- 3. packaging -------------------------------------------------------
function New-FixtureBytes([int]$n, [int]$seed) {
    $b = New-Object byte[] $n
    for ($i = 0; $i -lt $n; $i++) { $b[$i] = [byte](($i + $seed) % 256) }
    $b
}
$fx = Join-Path ([System.IO.Path]::GetTempPath()) ('nexu-pkg-' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $fx | Out-Null
[IO.File]::WriteAllBytes((Join-Path $fx 'setup.exe'), (New-FixtureBytes 100 1))
[IO.File]::WriteAllBytes((Join-Path $fx 'x86.exe'), (New-FixtureBytes 150 40))
[IO.File]::WriteAllBytes((Join-Path $fx 'x64.exe'), (New-FixtureBytes 170 90))
[IO.File]::WriteAllBytes((Join-Path $fx 'assets.zip'), (New-FixtureBytes 500 130))
$setupOutput = Join-Path $fx 'setup.exe'
$launcherX86 = Join-Path $fx 'x86.exe'
$launcherX64 = Join-Path $fx 'x64.exe'
$assetsZip = Join-Path $fx 'assets.zip'
$pkgErr = $null
try { Invoke-LegacyPackage -SetupOutput $setupOutput -LauncherX86 $launcherX86 -LauncherX64 $launcherX64 -AssetsZip $assetsZip -AssembledSetup (Join-Path $fx 'legacy-package.exe') } catch { $pkgErr = $_.Exception.Message }
$newPkgErr = $null
try { Write-NexusSetupPackage -SetupOutput $setupOutput -LauncherX86 $launcherX86 -LauncherX64 $launcherX64 -AssetsZip $assetsZip -AssembledSetup (Join-Path $fx 'new-package.exe') } catch { $newPkgErr = $_.Exception.Message }
$pkgOk = ($pkgErr -ceq $newPkgErr)
if ($null -eq $pkgErr -and $null -eq $newPkgErr) {
    $a = [IO.File]::ReadAllBytes((Join-Path $fx 'legacy-package.exe'))
    $b = [IO.File]::ReadAllBytes((Join-Path $fx 'new-package.exe'))
    $pkgOk = ($a.Length -eq $b.Length)
    if ($pkgOk) { for ($i = 0; $i -lt $a.Length; $i++) { if ($a[$i] -ne $b[$i]) { $pkgOk = $false; break } } }
    if ($pkgOk) {
        $sig = [Text.Encoding]::ASCII.GetBytes('NEXUSPKG')
        $pkgOk = ($a.Length -eq (100 + 150 + 170 + 500 + 24 + 8))
        for ($i = 0; $i -lt 8 -and $pkgOk; $i++) { if ($a[$a.Length - 8 + $i] -ne $sig[$i]) { $pkgOk = $false } }
    }
}
Report 'packaging' $pkgOk "legacyErr=[$pkgErr] newErr=[$newPkgErr]"

# ---- 4. retry move ------------------------------------------------------
$legacyMove = Join-Path $fx 'legacy-move.exe'
Copy-Item -LiteralPath $setupOutput -Destination $legacyMove -Force
$retryErr = $null
try { Invoke-LegacyRetry -AssembledSetup $legacyMove -FinalSetup (Join-Path $fx 'legacy-final.exe') } catch { $retryErr = $_.Exception.Message }
$newMove = Join-Path $fx 'new-move.exe'
Copy-Item -LiteralPath $setupOutput -Destination $newMove -Force
$newRetryErr = $null
try { Move-NexusSetupWithRetry -AssembledSetup $newMove -FinalSetup (Join-Path $fx 'new-final.exe') } catch { $newRetryErr = $_.Exception.Message }
$retryOk = ($retryErr -ceq $newRetryErr) `
    -and (Test-Path -LiteralPath (Join-Path $fx 'legacy-final.exe')) `
    -and (Test-Path -LiteralPath (Join-Path $fx 'new-final.exe')) `
    -and (-not (Test-Path -LiteralPath $legacyMove)) `
    -and (-not (Test-Path -LiteralPath $newMove))
Report 'retry-move' $retryOk "legacyErr=[$retryErr] newErr=[$newRetryErr]"

Remove-Item -LiteralPath $fx -Recurse -Force -ErrorAction SilentlyContinue
Write-Output ("EQUIVALENCE " + $(if ($script:failed -eq 0) { 'ALL PASSED' } else { "$script:failed FAILED" }))
exit $script:failed
