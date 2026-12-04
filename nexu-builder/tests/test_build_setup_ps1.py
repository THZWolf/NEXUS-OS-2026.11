"""Tests for the PowerShell build scripts in ``nexus-setup/``.

Two layers:

* source-level checks (always run when the files are present) -- encoding,
  wiring of the orchestrator to ``BuildSetup.Common.ps1``, and the publish
  path literals that the setup script must keep resolving;
* an executable harness (Windows only) that dot-sources the common file and
  asserts the exact build paths, the ASCII transform rules, the packaging
  trailer bytes and the retry-move behaviour.  CI runs on ubuntu without
  Windows PowerShell, so that layer skips there.
"""

import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SETUP_DIR = REPO / "nexus-setup"
COMMON = SETUP_DIR / "BuildSetup.Common.ps1"
MAIN = SETUP_DIR / "Build-Setup.ps1"

# Pre-refactor copy kept by the build-tooling refactor pass.  Optional: the
# checks derived from it skip when the backup is not on this machine.
BACKUP = Path(
    os.environ.get(
        "NEXUS_BUILD_SETUP_BACKUP",
        r"C:\Users\Salles\AppData\Local\Temp\opencode"
        r"\nexus-refactor-ps1\Build-Setup.original.ps1",
    )
)

PUBLISH_X86 = (
    r"nexus-desktop\bin\Release\net10.0-windows"
    r"\win-x86\publish\NexusDesktop.exe"
)
PUBLISH_X64 = (
    r"nexus-desktop\bin\Release\net10.0-windows"
    r"\win-x64\publish\NexusDesktop.exe"
)

HELPER_FUNCTIONS = [
    "Get-NexusBuildPaths",
    "ConvertTo-WindowsSecurityCenterText",
    "ConvertTo-WindowsDashboardText",
    "Set-GodseyeLoopbackBinding",
    "Disable-SaturnBrowserAutoOpen",
    "Write-NexusSetupPackage",
    "Move-NexusSetupWithRetry",
]

# The orchestrator must delegate to the helpers instead of carrying the
# logic itself.
ORCHESTRATOR_CALLS = [
    r'. "$PSScriptRoot\BuildSetup.Common.ps1"',
    "Get-NexusBuildPaths -ProjectRoot $projectRoot -SetupRoot $PSScriptRoot",
    "$securityText = ConvertTo-WindowsSecurityCenterText "
    "([System.IO.File]::ReadAllText($securityCenterFile))",
    "$dashboardText = ConvertTo-WindowsDashboardText "
    "([System.IO.File]::ReadAllText($dashboardFile))",
    "$serverText = Set-GodseyeLoopbackBinding "
    "([System.IO.File]::ReadAllText($serverFile))",
    "$saturnText = Disable-SaturnBrowserAutoOpen "
    "([System.IO.File]::ReadAllText($saturnFile))",
    "Write-NexusSetupPackage -SetupOutput $setupOutput "
    "-LauncherX86 $launcherX86 -LauncherX64 $launcherX64 "
    "-AssetsZip $assetsZip -AssembledSetup $assembledSetup",
    "Move-NexusSetupWithRetry -AssembledSetup $assembledSetup "
    "-FinalSetup $finalSetup",
]

FILES_PRESENT = COMMON.exists() and MAIN.exists()
POWERSHELL = shutil.which("powershell") or shutil.which("powershell.exe")

# Pure-ASCII executable harness; the placeholder is replaced with the repo
# root when the test runs.  ASCII keeps it independent of the Windows code
# page PowerShell 5.1 uses for no-BOM scripts.
HARNESS = r"""$ErrorActionPreference = 'Stop'
$root = '@@ROOT@@'
$common = Join-Path $root 'nexus-setup\BuildSetup.Common.ps1'
$main = Join-Path $root 'nexus-setup\Build-Setup.ps1'
$script:failed = 0
$script:passed = 0
function Report($name, $ok, $detail) {
    if ($ok) { $script:passed++; Write-Output ('PASS ' + $name) }
    else { $script:failed++; Write-Output ('FAIL ' + $name + ' :: ' + $detail) }
}

# ---- 0. both scripts parse ------------------------------------------------
foreach ($file in @($common, $main)) {
    $tokens = $null
    $errors = $null
    [System.Management.Automation.Language.Parser]::ParseFile($file, [ref]$tokens, [ref]$errors) | Out-Null
    Report ('parse ' + [System.IO.Path]::GetFileName($file)) ($errors.Count -eq 0) (($errors | ForEach-Object { $_.Message }) -join '; ')
}

. $common

# ---- 1. exact build-path literals ---------------------------------------
$paths = Get-NexusBuildPaths -ProjectRoot 'C:\proj' -SetupRoot 'C:\setup'
$expectedPaths = @{
    DesktopProject = 'C:\proj\nexus-desktop\NexusDesktop.csproj'
    SetupProject   = 'C:\setup\NexusSetup.csproj'
    LauncherX86    = 'C:\proj\nexus-desktop\bin\Release\net10.0-windows\win-x86\publish\NexusDesktop.exe'
    LauncherX64    = 'C:\proj\nexus-desktop\bin\Release\net10.0-windows\win-x64\publish\NexusDesktop.exe'
    SetupOutput    = 'C:\setup\bin\Release\net10.0-windows\win-x86\publish\NexusDesktopOS-Setup.exe'
    FinalSetup     = 'C:\setup\NexusDesktopOS-Security-Setup-2026.10.exe'
}
$pathDiff = @()
foreach ($key in $expectedPaths.Keys) {
    if ($paths.$key -cne $expectedPaths[$key]) { $pathDiff += ($key + '=[' + $paths.$key + ']') }
}
Report 'Get-NexusBuildPaths literals' ($pathDiff.Count -eq 0) ($pathDiff -join '; ')

# ---- 2. publish outputs resolvable on disk ------------------------------
$repoPaths = Get-NexusBuildPaths -ProjectRoot $root -SetupRoot (Join-Path $root 'nexus-setup')
$winRoot = Join-Path $root 'nexus-desktop\bin\Release\net10.0-windows'
$absent = @()
if (Test-Path -LiteralPath (Join-Path $winRoot 'win-x86')) {
    if (-not (Test-Path -LiteralPath $repoPaths.LauncherX86)) { $absent += $repoPaths.LauncherX86 }
}
if (Test-Path -LiteralPath (Join-Path $winRoot 'win-x64')) {
    if (-not (Test-Path -LiteralPath $repoPaths.LauncherX64)) { $absent += $repoPaths.LauncherX64 }
}
Report 'publish outputs found on disk' ($absent.Count -eq 0) ($absent -join '; ')

# ---- 3. security-center transform (ASCII rules) -------------------------
$secIn = (@(
    '<div class="callout">Original callout body.</div>'
    "'instalado' DEBIAN 13 XFCE AMD64 no sistema: yes"
    "O daemon i2pd is running'"
    "O pacote dnsutils ok'"
    "Pacote tor missing'"
) -join "`n")
$secExpected = (@(
    '<div class="callout">Catalogo de ferramentas Linux: itens marcados Linux / ISO nao sao instalados no Windows. Este app executa Godseye e Saturn localmente e oferece configuracao opcional do OpenJarvis. Use ferramentas de avaliacao somente em sistemas proprios ou autorizados.</div>'
    "'Linux / ISO' WINDOWS NATIVE APP na edicao Linux: yes"
    "Linux edition only; this Windows app does not install or start i2pd'"
    "Linux edition only; this Windows app does not install or start DNSCrypt Proxy'"
    "Tor is optional in Linux; this Windows app does not change network routing'"
) -join "`n")
$secOut = ConvertTo-WindowsSecurityCenterText $secIn
Report 'ConvertTo-WindowsSecurityCenterText' ($secOut -ceq $secExpected) ('expected=[' + $secExpected + '] actual=[' + $secOut + ']')

# ---- 4. dashboard transform (ASCII rules) -------------------------------
$dashIn = (@(
    '<a href="https://github.com/open-jarvis/OpenJarvis">OpenJarvis</a>'
    'DEBIAN LIVE session ready'
) -join "`n")
$dashExpected = (@(
    '<a href="nexus://openjarvis">OpenJarvis</a>'
    'WINDOWS NATIVO session ready'
) -join "`n")
$dashOut = ConvertTo-WindowsDashboardText $dashIn
Report 'ConvertTo-WindowsDashboardText' ($dashOut -ceq $dashExpected) ('expected=[' + $dashExpected + '] actual=[' + $dashOut + ']')

# ---- 5. Godseye loopback binding ----------------------------------------
$godOut = Set-GodseyeLoopbackBinding 'server.listen(PORT, () => {'
Report 'Set-GodseyeLoopbackBinding binds loopback' ($godOut -ceq "server.listen(PORT, '127.0.0.1', () => {") ('actual=[' + $godOut + ']')
$godThrew = $false
try { Set-GodseyeLoopbackBinding 'no listen call here' | Out-Null } catch { $godThrew = $true }
Report 'Set-GodseyeLoopbackBinding throws when absent' $godThrew 'no exception raised'

# ---- 6. Saturn browser auto-open ----------------------------------------
$satIn = '    threading.Timer(0.8, lambda: webbrowser.open(url)).start()'
$satOut = Disable-SaturnBrowserAutoOpen $satIn
Report 'Disable-SaturnBrowserAutoOpen rewrites the timer' ($satOut -ceq '    # Nexus Desktop opens the panel in its embedded WebView2.') ('actual=[' + $satOut + ']')
$satThrew = $false
# Same call without the exact indentation: the literal Replace misses it and
# the guard must reject the text instead of silently keeping the timer.
try { Disable-SaturnBrowserAutoOpen 'threading.Timer(0.8, lambda: webbrowser.open(url)).start()' | Out-Null } catch { $satThrew = $true }
Report 'Disable-SaturnBrowserAutoOpen throws when unapplied' $satThrew 'no exception raised'

# ---- 7. packaging layout and trailer ------------------------------------
$fx = Join-Path ([System.IO.Path]::GetTempPath()) ('nexu-pkg-' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $fx | Out-Null
function New-NexusFixture([string]$name, [int]$size, [int]$seed) {
    $buffer = New-Object byte[] $size
    for ($i = 0; $i -lt $size; $i++) { $buffer[$i] = [byte](($i + $seed) % 256) }
    [System.IO.File]::WriteAllBytes((Join-Path $fx $name), $buffer)
}
New-NexusFixture 'setup.exe' 100 1
New-NexusFixture 'x86.exe' 150 40
New-NexusFixture 'x64.exe' 170 90
New-NexusFixture 'assets.zip' 500 130
$setupOutput = Join-Path $fx 'setup.exe'
$launcherX86 = Join-Path $fx 'x86.exe'
$launcherX64 = Join-Path $fx 'x64.exe'
$assetsZip = Join-Path $fx 'assets.zip'
$package = Join-Path $fx 'package.exe'
Write-NexusSetupPackage -SetupOutput $setupOutput -LauncherX86 $launcherX86 -LauncherX64 $launcherX64 -AssetsZip $assetsZip -AssembledSetup $package
$actual = [System.IO.File]::ReadAllBytes($package)
$expected = @()
$expected += [System.IO.File]::ReadAllBytes($setupOutput)
$expected += [System.IO.File]::ReadAllBytes($launcherX86)
$expected += [System.IO.File]::ReadAllBytes($launcherX64)
$expected += [System.IO.File]::ReadAllBytes($assetsZip)
$expected += [BitConverter]::GetBytes([UInt64]150)
$expected += [BitConverter]::GetBytes([UInt64]170)
$expected += [BitConverter]::GetBytes([UInt64]500)
$expected += [System.Text.Encoding]::ASCII.GetBytes('NEXUSPKG')
$pkgOk = ($actual.Length -eq $expected.Length)
if ($pkgOk) {
    for ($i = 0; $i -lt $actual.Length; $i++) {
        if ($actual[$i] -ne $expected[$i]) { $pkgOk = $false; break }
    }
}
Report 'Write-NexusSetupPackage layout and trailer' $pkgOk ('expected length ' + $expected.Length + ' actual length ' + $actual.Length)
$pkgThrew = $false
try {
    Write-NexusSetupPackage -SetupOutput $setupOutput -LauncherX86 (Join-Path $fx 'absent-x86.exe') -LauncherX64 $launcherX64 -AssetsZip $assetsZip -AssembledSetup (Join-Path $fx 'never.exe')
} catch { $pkgThrew = $true }
Report 'Write-NexusSetupPackage throws for a missing launcher' $pkgThrew 'no exception raised'

# ---- 8. retry move -------------------------------------------------------
$moveSrc = Join-Path $fx 'move-src.exe'
Copy-Item -LiteralPath $setupOutput -Destination $moveSrc -Force
$moveDst = Join-Path $fx 'move-dst.exe'
Move-NexusSetupWithRetry -AssembledSetup $moveSrc -FinalSetup $moveDst
Report 'Move-NexusSetupWithRetry moves the file' ((Test-Path -LiteralPath $moveDst) -and (-not (Test-Path -LiteralPath $moveSrc))) 'source or destination missing'
$retryThrew = $false
try { Move-NexusSetupWithRetry -AssembledSetup (Join-Path $fx 'absent-move.exe') -FinalSetup (Join-Path $fx 'never-move.exe') } catch { $retryThrew = $true }
Report 'Move-NexusSetupWithRetry throws for a missing source' $retryThrew 'no exception raised'

Remove-Item -LiteralPath $fx -Recurse -Force -ErrorAction SilentlyContinue
Write-Output ('SUMMARY passed=' + $script:passed + ' failed=' + $script:failed)
exit $script:failed
"""


@unittest.skipUnless(FILES_PRESENT, "nexus-setup build scripts are not present")
class SourceLayoutTests(unittest.TestCase):
    """Source-level guards that run without PowerShell (e.g. on CI)."""

    def read_main(self):
        return MAIN.read_text(encoding="utf-8")

    def read_common(self):
        return COMMON.read_text(encoding="utf-8")

    def test_files_keep_utf8_no_bom_and_lf_endings(self):
        # PowerShell 5.1 decodes no-BOM scripts as ANSI; adding a BOM or CRLF
        # would change how the literals (including accents) are parsed.
        for path in (COMMON, MAIN):
            with self.subTest(path=path.name):
                data = path.read_bytes()
                self.assertFalse(data.startswith(b"\xef\xbb\xbf"), "BOM added")
                self.assertNotIn(b"\r", data, "CRLF line endings added")

    def test_common_defines_every_helper(self):
        common = self.read_common()
        for name in HELPER_FUNCTIONS:
            with self.subTest(function=name):
                self.assertIn(f"function {name}", common)

    def test_publish_paths_are_preserved(self):
        common = self.read_common()
        self.assertIn(PUBLISH_X86, common)
        self.assertIn(PUBLISH_X64, common)
        self.assertIn(r"bin\Release\net10.0-windows\win-x86\publish"
                      r"\NexusDesktopOS-Setup.exe", common)
        self.assertIn("NexusDesktopOS-Security-Setup-2026.10.exe", common)

    def test_orchestrator_delegates_to_the_common_helpers(self):
        main = self.read_main()
        for call in ORCHESTRATOR_CALLS:
            with self.subTest(call=call[:60]):
                self.assertIn(call, main)

    def test_orchestrator_stays_thin(self):
        # The inline transform/packaging/retry logic must live in the common
        # file, not be duplicated in the orchestrator.
        main = self.read_main()
        self.assertNotIn("[regex]::Replace", main)
        self.assertNotIn(".Replace(", main)
        self.assertLessEqual(len(main.splitlines()), 120)
        self.assertIn("try {", main)
        self.assertIn("finally {", main)


@unittest.skipUnless(
    FILES_PRESENT and POWERSHELL,
    "Windows PowerShell and the nexus-setup scripts are required",
)
class PowerShellHarnessTests(unittest.TestCase):
    """Run the generated harness with Windows PowerShell 5.1."""

    def run_harness(self):
        try:
            root = str(REPO)
            script = HARNESS.replace("@@ROOT@@", root.replace("'", "''"))
            script.encode("ascii")
        except UnicodeEncodeError:
            self.skipTest("repository path is not ASCII")
        with tempfile.TemporaryDirectory() as tmp:
            harness = Path(tmp) / "harness.ps1"
            harness.write_text(script, encoding="ascii", newline="\n")
            return subprocess.run(
                [POWERSHELL, "-NoProfile", "-ExecutionPolicy", "Bypass",
                 "-File", str(harness)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=180,
            )

    def test_harness_reports_no_failures(self):
        result = self.run_harness()
        lines = [line for line in result.stdout.splitlines() if line.strip()]
        failures = [line for line in lines if line.startswith("FAIL")]
        passes = [line for line in lines if line.startswith("PASS")]
        self.assertEqual(
            result.returncode, 0,
            "harness failed:\n" + "\n".join(lines) + "\n" + result.stderr,
        )
        self.assertEqual(failures, [])
        # parse(2) + paths + disk + 4 transforms + 2 throws + packaging(2)
        # + retry(2)
        self.assertGreaterEqual(len(passes), 12)


@unittest.skipUnless(FILES_PRESENT and BACKUP.exists(),
                     "the pre-refactor Build-Setup.ps1 backup is not present")
class BackupEquivalenceTests(unittest.TestCase):
    """The helpers must contain the original logic, byte for byte."""

    def test_transform_statements_came_from_the_original(self):
        backup = BACKUP.read_text(encoding="utf-8")
        common = COMMON.read_text(encoding="utf-8")
        main = MAIN.read_text(encoding="utf-8")
        statements = [
            line.strip()
            for line in backup.splitlines()
            if line.strip().startswith("$") and "Replace(" in line
        ]
        self.assertGreaterEqual(len(statements), 10)
        for statement in statements:
            with self.subTest(statement=statement[:60]):
                self.assertIn(statement, common)
                self.assertNotIn(statement, main)

    def test_path_literals_came_from_the_original(self):
        backup_lines = BACKUP.read_text(encoding="utf-8").splitlines()
        path_block = backup_lines[2:8]
        self.assertEqual(len(path_block), 6)
        common = COMMON.read_text(encoding="utf-8")
        for line in path_block:
            self.assertIn("Join-Path", line)
            for literal in re.findall(r"'([^']+)'", line):
                with self.subTest(literal=literal):
                    self.assertIn(literal, common)

    def test_packaging_and_retry_bodies_came_from_the_original(self):
        backup = BACKUP.read_text(encoding="utf-8")
        common = COMMON.read_text(encoding="utf-8")
        markers = ["'NEXUSPKG'", "$signature = [System.Text.Encoding]::ASCII",
                   "for ($attempt = 0; $attempt -lt 20"]
        for marker in markers:
            with self.subTest(marker=marker):
                self.assertIn(marker, backup)
                self.assertIn(marker, common)


if __name__ == "__main__":
    unittest.main()
