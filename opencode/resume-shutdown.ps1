$ErrorActionPreference = "Stop"
$vbm = "C:\Program Files\Oracle\VBoxManage.exe"
& $vbm startvm NEXUS --type gui
Write-Output "VM_RESUMED"
Start-Sleep -Seconds 15
& $vbm controlvm NEXUS acpipowerbutton
Write-Output "ACPI_SENT"
$deadline = (Get-Date).AddSeconds(180)
while ((Get-Date) -lt $deadline) {
    $s = (& $vbm showvminfo NEXUS --machinereadable | Select-String -Pattern '^VMState=').Line
    if ($s -match 'poweroff') { Write-Output "VM_POWERED_OFF"; break }
    Start-Sleep -Seconds 10
}
(& $vbm showvminfo NEXUS --machinereadable | Select-String -Pattern '^VMState=')
Write-Output "DONE"
