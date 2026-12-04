$ErrorActionPreference = "Stop"
$vbm = "C:\Program Files\Oracle\VBoxManage.exe"
$iso = "C:\Users\Salles\AppData\Local\Temp\opencode\NexusDesktopOS-Security-2026.11-amd64.hybrid.iso"
& $vbm storageattach NEXUS --storagectl SATA --port 0 --device 0 --type dvddrive --medium $iso
Write-Output "ISO_ATTACHED_OK"
& $vbm startvm NEXUS --type gui
Write-Output "VM_STARTED"
Start-Sleep -Seconds 30
& $vbm controlvm NEXUS screenshotpng "C:\Users\Salles\AppData\Local\Temp\opencode\vm-test\PHASE3_ISO2_30s.png"
Write-Output "SHOT30_OK"
Start-Sleep -Seconds 40
& $vbm controlvm NEXUS screenshotpng "C:\Users\Salles\AppData\Local\Temp\opencode\vm-test\PHASE3_ISO2_70s.png"
Write-Output "SHOT70_OK"
Start-Sleep -Seconds 40
& $vbm controlvm NEXUS screenshotpng "C:\Users\Salles\AppData\Local\Temp\opencode\vm-test\PHASE3_ISO2_110s.png"
Write-Output "SHOT110_OK"
& $vbm controlvm NEXUS acpipowerbutton
Write-Output "ACPI_SENT"
$deadline = (Get-Date).AddSeconds(180)
while ((Get-Date) -lt $deadline) {
    $s = (& $vbm showvminfo NEXUS --machinereadable | Select-String -Pattern '^VMState=').Line
    if ($s -match 'poweroff') { Write-Output "VM_POWERED_OFF"; break }
    Start-Sleep -Seconds 10
}
(& $vbm showvminfo NEXUS --machinereadable | Select-String -Pattern '^VMState=')
Write-Output "CYCLE_DONE"
