param(
    [string]$Iso = "C:\Users\Salles\AppData\Local\Temp\opencode\NexusDesktopOS-Security-2026.11-amd64.hybrid.iso",
    [string]$Vm = "NEXUS"
)
$ErrorActionPreference = "Continue"
$vbm = "C:\Program Files\Oracle\VBoxManage.exe"
$outDir = "C:\Users\Salles\AppData\Local\Temp\opencode\vm-test"
New-Item -ItemType Directory -Force -Path $outDir | Out-Null
$log = Join-Path $outDir "vm-test.log"
function Log($msg) {
    $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $line = "$ts $msg"
    Add-Content -Path $log -Value $line
    Write-Output $line
}
function Get-VMState {
    $line = (& $vbm showvminfo $Vm --machinereadable | Select-String '^VMState=').Line
    return ($line -split '"')[1]
}
function Shot($name) {
    $p = Join-Path $outDir "$name.png"
    & $vbm controlvm $Vm screenshotpng $p 2>$null | Out-Null
    Log "screenshot: $p"
}
function SendText($text) {
    & $vbm controlvm $Vm keyboardputstring $text 2>$null | Out-Null
}
function SendEnter {
    & $vbm controlvm $Vm keyboardputscancode 1c 9c 2>$null | Out-Null
}
function SendCtrlAltT {
    & $vbm controlvm $Vm keyboardputscancode 1d 38 14 94 b8 9d 2>$null | Out-Null
}

Log "=== NEXUS VM boot-to-shutdown test ==="
$state = Get-VMState
Log "initial state: $state"
if ($state -ne "poweroff") {
    & $vbm controlvm $Vm poweroff 2>$null | Out-Null
    Start-Sleep -Seconds 3
}

if (-not (Test-Path $Iso)) {
    Log "ISO not found: $Iso"
    exit 1
}
Log "ISO: $Iso ($((Get-Item $Iso).Length) bytes)"
& $vbm storageattach $Vm --storagectl SATA --port 0 --device 0 --type dvddrive --medium $Iso 2>&1 | ForEach-Object { Log $_ }
& $vbm modifyvm $Vm --boot1 dvd --boot2 disk --boot3 none --boot4 none 2>&1 | ForEach-Object { Log $_ }

& $vbm startvm $Vm --type gui 2>&1 | ForEach-Object { Log $_ }
Log "VM started"
Start-Sleep -Seconds 5
Shot "01-boot-5s"
Start-Sleep -Seconds 15
Shot "02-boot-20s"
Start-Sleep -Seconds 20
Shot "03-boot-40s"
Start-Sleep -Seconds 20
Shot "04-boot-60s"
Start-Sleep -Seconds 30
Shot "05-boot-90s"

# Open a terminal (Ctrl+Alt+T) and run diagnostics from inside the guest.
SendCtrlAltT
Start-Sleep -Seconds 3
Shot "06-terminal"

SendText "systemctl is-system-running"
SendEnter
Start-Sleep -Seconds 2
SendText "systemctl --failed --no-pager"
SendEnter
Start-Sleep -Seconds 2
Shot "07-systemctl"

SendText "curl -sS http://127.0.0.1:8765/health"
SendEnter
Start-Sleep -Seconds 2
SendText "curl -sS http://127.0.0.1:8766/health"
SendEnter
Start-Sleep -Seconds 2
SendText "ss -ltn"
SendEnter
Start-Sleep -Seconds 2
Shot "08-services"

SendText "sudo -n id"
SendEnter
Start-Sleep -Seconds 2
SendText "ls /opt/nexus-os"
SendEnter
Start-Sleep -Seconds 2
Shot "09-root-sudo"

SendText "sudo /opt/nexus-os/sanity-test.sh"
SendEnter
Start-Sleep -Seconds 10
Shot "10-sanity"

Log "requesting ACPI shutdown"
& $vbm controlvm $Vm acpipowerbutton 2>$null | Out-Null
for ($i = 0; $i -lt 90; $i++) {
    Start-Sleep -Seconds 2
    $state = Get-VMState
    if ($state -eq "poweroff") { break }
}
$state = Get-VMState
Log "final state: $state"
if ($state -eq "poweroff") {
    Log "RESULT: VM booted, ran diagnostics, and powered off cleanly."
} else {
    Log "RESULT: VM did not power off within 180s (state=$state)."
}
Log "=== done ==="
