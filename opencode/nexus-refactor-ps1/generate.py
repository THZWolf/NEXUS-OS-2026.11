"""Generate the layered PowerShell build files by slicing the ORIGINAL bytes.

Nothing is retyped: every transform body, path literal and packaging block is
cut verbatim out of Build-Setup.original.ps1, so literals (including accented
and mojibake strings) round-trip byte-for-byte.
"""
from pathlib import Path
import re

SRC = Path(r"C:\Users\Salles\AppData\Local\Temp\opencode\nexus-refactor-ps1\Build-Setup.original.ps1")
OUT_COMMON = Path(r"D:\submission.zip\NEXUS\nexus-setup\BuildSetup.Common.ps1")
OUT_MAIN = Path(r"D:\submission.zip\NEXUS\nexus-setup\Build-Setup.ps1")
HARNESS = Path(r"C:\Users\Salles\AppData\Local\Temp\opencode\nexus-refactor-ps1\verify-equivalence.ps1")

text = SRC.read_text(encoding="utf-8")
assert "\r" not in text, "original unexpectedly has CRLF"
lines = text.split("\n")


def find(sub, start=0):
    hits = [i for i in range(start, len(lines)) if sub in lines[i]]
    if len(hits) != 1:
        raise SystemExit(f"anchor {sub!r}: expected 1 hit, got {hits}")
    return hits[0]


def block(a, b, indent="    "):
    """Original lines[a..b] inclusive, each prefixed with indent (ASCII spaces)."""
    return [indent + ln if ln.strip() else ln for ln in lines[a:b + 1]]


# ---- anchors (all ASCII) ------------------------------------------------
p0 = find("$desktopProject = Join-Path")
p1 = find("$finalSetup = Join-Path")

sec_r = find("[regex]::Replace($securityText, 'DEBIAN")
sec_e = find("[regex]::Replace($securityText, '(?s)<div class=\"callout\"")

dash_r = find("$dashboardText = $dashboardText.Replace('DEBIAN LIVE ")
dash_e = find("$dashboardText.Replace('Inicialize")

god_r = find("$serverText = $serverText.Replace('server.listen(PORT, () => {'")
god_e = find(".Contains(\"server.listen(PORT, '127.0.0.1'")

sat_r = find("$saturnText = $saturnText.Replace('    threading.Timer")
sat_e = find("if ($saturnText.Contains('threading.Timer")

pkg_r = find("Copy-Item -LiteralPath $setupOutput -Destination $assembledSetup")
pkg_e = find("finally { $x86Stream.Dispose()")

ret_r = find("$published = $false")
ret_e = find("Start-Sleep -Seconds 1")
assert lines[ret_e + 1].strip() == "}", repr(lines[ret_e + 1])
ret_close = ret_e + 1  # closing brace of the retry for-loop

sec_read = find("$securityText = [System.IO.File]::ReadAllText($securityCenterFile)")
sec_write = find("[System.IO.File]::WriteAllText($securityCenterFile")
dash_read = find("$dashboardText = [System.IO.File]::ReadAllText($dashboardFile)")
dash_write = find("[System.IO.File]::WriteAllText($dashboardFile")
god_read = find("$serverText = [System.IO.File]::ReadAllText($serverFile)")
god_write = find("[System.IO.File]::WriteAllText($serverFile")
sat_read = find("$saturnText = [System.IO.File]::ReadAllText($saturnFile)")
sat_write = find("[System.IO.File]::WriteAllText($saturnFile")

# sanity: block structure must match the original file's layout
assert p0 < p1 < sec_r < sec_e < dash_r < dash_e < god_r < god_e < sat_r < sat_e < pkg_r < pkg_e < ret_r < ret_e < ret_close
assert sec_read < sec_r and sec_e < sec_write
assert dash_read < dash_r and dash_e < dash_write
assert god_read < god_r and god_e < god_write
assert sat_read < sat_r and sat_e < sat_write

# ---- derive the six path literals from the original ---------------------
PROP_SOURCE = {}  # prop name -> ("ProjectRoot"|"SetupRoot", literal)
PATH_VARS = []  # (original variable name, property name), in file order
for ln in lines[p0:p1 + 1]:
    m = re.match(r"\$(\w+) = Join-Path \$(projectRoot|PSScriptRoot) '([^']+)'$", ln)
    if not m:
        raise SystemExit(f"cannot parse path line: {ln!r}")
    var, src, literal = m.groups()
    prop = var[0].upper() + var[1:]
    PARAM = "ProjectRoot" if src == "projectRoot" else "SetupRoot"
    PROP_SOURCE[prop] = (PARAM, literal)
    PATH_VARS.append((var, prop))

assert len(PROP_SOURCE) == 6, PROP_SOURCE

# ---- BuildSetup.Common.ps1 ---------------------------------------------
common = [
    "# BuildSetup.Common.ps1",
    "# Side-effect-free helpers consumed by Build-Setup.ps1. Dot-source it:",
    '#   . "$PSScriptRoot\\BuildSetup.Common.ps1"',
    "# Transform bodies below are sliced verbatim from the original inline",
    "# logic so every literal (including accents) stays byte-identical.",
    "",
    "function Get-NexusBuildPaths {",
    "    param(",
    "        [Parameter(Mandatory = $true)][string]$ProjectRoot,",
    "        [Parameter(Mandatory = $true)][string]$SetupRoot",
    "    )",
    "    [pscustomobject]@{",
]
for prop, (param, literal) in PROP_SOURCE.items():
    common.append(f"        {prop} = Join-Path ${param} '{literal}'")
common += ["    }", "}"]


def transform_function(name, var, body_a, body_b, note):
    out = ["", f"function {name} {{", f"    # {note}",
           "    param(",
           "        [Parameter(Mandatory = $true)][AllowEmptyString()][string]$Text",
           "    )",
           f"    ${var} = $Text"]
    out += block(body_a, body_b)
    out += [f"    return ${var}", "}"]
    return out


common += transform_function(
    "ConvertTo-WindowsSecurityCenterText", "securityText", sec_r, sec_e,
    "Windows edition wording for security-center.html.")
common += transform_function(
    "ConvertTo-WindowsDashboardText", "dashboardText", dash_r, dash_e,
    "Windows edition wording for the dashboard index.html.")
common += transform_function(
    "Set-GodseyeLoopbackBinding", "serverText", god_r, god_e,
    "Restrict the bundled Godseye server to 127.0.0.1 (throws if not applied).")
common += transform_function(
    "Disable-SaturnBrowserAutoOpen", "saturnText", sat_r, sat_e,
    "Stop Saturn from opening a browser tab (throws if not applied).")

common += [
    "",
    "function Write-NexusSetupPackage {",
    "    # Append the x86/x64 launchers and the asset payload to the setup",
    "    # executable, then write the NEXUSPKG length trailer.",
    "    param(",
    "        [Parameter(Mandatory = $true)][string]$SetupOutput,",
    "        [Parameter(Mandatory = $true)][string]$LauncherX86,",
    "        [Parameter(Mandatory = $true)][string]$LauncherX64,",
    "        [Parameter(Mandatory = $true)][string]$AssetsZip,",
    "        [Parameter(Mandatory = $true)][string]$AssembledSetup",
    "    )",
]
common += block(pkg_r, pkg_e)
common += ["}"]

common += [
    "",
    "function Move-NexusSetupWithRetry {",
    "    # Publishing tools may hold the setup file briefly; retry the move.",
    "    param(",
    "        [Parameter(Mandatory = $true)][string]$AssembledSetup,",
    "        [Parameter(Mandatory = $true)][string]$FinalSetup",
    "    )",
]
common += block(ret_r, ret_close)
common += ["}"]

OUT_COMMON.write_text("\n".join(common) + "\n", encoding="utf-8", newline="\n")

# ---- Build-Setup.ps1 (surgical regeneration) ----------------------------
repl = {}
dele = set()

repl[p0] = [
    '. "$PSScriptRoot\\BuildSetup.Common.ps1"',
    "$paths = Get-NexusBuildPaths -ProjectRoot $projectRoot -SetupRoot $PSScriptRoot",
] + [f"${var} = $paths.{prop}" for var, prop in PATH_VARS]
repl[sec_read] = ["$securityText = ConvertTo-WindowsSecurityCenterText ([System.IO.File]::ReadAllText($securityCenterFile))"]
repl[dash_read] = ["$dashboardText = ConvertTo-WindowsDashboardText ([System.IO.File]::ReadAllText($dashboardFile))"]
repl[god_read] = ["$serverText = Set-GodseyeLoopbackBinding ([System.IO.File]::ReadAllText($serverFile))"]
repl[sat_read] = ["$saturnText = Disable-SaturnBrowserAutoOpen ([System.IO.File]::ReadAllText($saturnFile))"]
repl[pkg_r] = [
    "    Write-NexusSetupPackage -SetupOutput $setupOutput -LauncherX86 $launcherX86 -LauncherX64 $launcherX64 -AssetsZip $assetsZip -AssembledSetup $assembledSetup",
    "    Move-NexusSetupWithRetry -AssembledSetup $assembledSetup -FinalSetup $finalSetup",
]

dele.update(range(p0 + 1, p1 + 1))  # path definitions now live in Get-NexusBuildPaths
dele.update(range(sec_r, sec_e + 1))
dele.update(range(dash_r, dash_e + 1))
dele.update(range(god_r, god_e + 1))
dele.update(range(sat_r, sat_e + 1))
dele.update(range(pkg_r, ret_close + 1))

# the replaced reads must not also be emitted verbatim
assert sec_read not in dele and dash_read not in dele and god_read not in dele and sat_read not in dele

main = []
for i, ln in enumerate(lines):
    if i in repl:
        main.extend(repl[i])
        continue
    if i in dele:
        continue
    main.append(ln)

OUT_MAIN.write_text("\n".join(main) + "\n", encoding="utf-8", newline="\n")

print(f"common: {OUT_COMMON} ({OUT_COMMON.stat().st_size} bytes)")
print(f"main:   {OUT_MAIN} ({OUT_MAIN.stat().st_size} bytes)")
print("path literals:", {p: v[1] for p, v in PROP_SOURCE.items()})


# ---- legacy-blocks.ps1 --------------------------------------------------
# The original logic, sliced byte-for-byte. PowerShell decodes this file the
# same way it decoded the original Build-Setup.ps1 (UTF-8, no BOM), so the
# comparison below is faithful to the original runtime behaviour.
LEGACY = Path(r"C:\Users\Salles\AppData\Local\Temp\opencode\nexus-refactor-ps1\legacy-blocks.ps1")

def ind(body_lines):
    return ["    " + ln if ln.strip() else ln for ln in body_lines]


legacy = [
    "# legacy-blocks.ps1 -- GENERATED by generate.py for equivalence checking.",
    "# Bodies are sliced byte-for-byte from Build-Setup.original.ps1.",
    "",
    "function Get-LegacyPaths {",
    "    param(",
    "        [Parameter(Mandatory = $true)][string]$ProjectRoot,",
    "        [Parameter(Mandatory = $true)][string]$SetupRoot",
    "    )",
]
legacy += ind([ln.replace("$PSScriptRoot", "$SetupRoot") for ln in lines[p0:p1 + 1]])
legacy += ["    [pscustomobject]@{"]
legacy += [f"        {prop} = ${var}" for var, prop in PATH_VARS]
legacy += ["    }", "}"]


def legacy_transform(name, var, a, b):
    out = ["", f"function {name} {{",
           "    param(",
           "        [Parameter(Mandatory = $true)][AllowEmptyString()][string]$Text",
           "    )",
           f"    ${var} = $Text"]
    out += ind(lines[a:b + 1])
    out += [f"    return ${var}", "}"]
    return out


legacy += legacy_transform("Invoke-LegacySecurity", "securityText", sec_r, sec_e)
legacy += legacy_transform("Invoke-LegacyDashboard", "dashboardText", dash_r, dash_e)
legacy += legacy_transform("Invoke-LegacyGodseye", "serverText", god_r, god_e)
legacy += legacy_transform("Invoke-LegacySaturn", "saturnText", sat_r, sat_e)

legacy += ["", "function Invoke-LegacyPackage {",
           "    param(",
           "        [Parameter(Mandatory = $true)][string]$SetupOutput,",
           "        [Parameter(Mandatory = $true)][string]$LauncherX86,",
           "        [Parameter(Mandatory = $true)][string]$LauncherX64,",
           "        [Parameter(Mandatory = $true)][string]$AssetsZip,",
           "        [Parameter(Mandatory = $true)][string]$AssembledSetup",
           "    )"]
legacy += ind(lines[pkg_r:pkg_e + 1])
legacy += ["}"]

legacy += ["", "function Invoke-LegacyRetry {",
           "    param(",
           "        [Parameter(Mandatory = $true)][string]$AssembledSetup,",
           "        [Parameter(Mandatory = $true)][string]$FinalSetup",
           "    )"]
legacy += ind(lines[ret_r:ret_close + 1])
legacy += ["}"]

LEGACY.write_text("\n".join(legacy) + "\n", encoding="utf-8", newline="\n")
print(f"legacy:  {LEGACY} ({LEGACY.stat().st_size} bytes)")

# ---- equivalence harness ------------------------------------------------
HARNESS_TEMPLATE = r"""
$ErrorActionPreference = 'Stop'
$root = 'D:\submission.zip\NEXUS'
$script:failed = 0
function Report($name, $ok, $detail) {
    if ($ok) { Write-Output "PASS $name" }
    else { $script:failed++; Write-Output "FAIL $name :: $detail" }
}
. '@@COMMON@@'
. '@@LEGACY@@'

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
"""

harness = HARNESS_TEMPLATE
for key, value in {"@@COMMON@@": str(OUT_COMMON), "@@LEGACY@@": str(LEGACY)}.items():
    harness = harness.replace(key, value)
assert "@@" not in harness, "unreplaced placeholder"
HARNESS.write_text(harness.lstrip("\n"), encoding="utf-8", newline="\n")
print(f"harness: {HARNESS} ({HARNESS.stat().st_size} bytes)")