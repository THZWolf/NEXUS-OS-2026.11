$ErrorActionPreference = "Stop"
$vbm = "C:\Program Files\Oracle\VBoxManage.exe"
$iso = "C:\Users\Salles\AppData\Local\Temp\opencode\NexusDesktopOS-Security-2026.11-amd64.hybrid.iso"
& $vbm storageattach NEXUS --storagectl SATA --port 0 --device 0 --type dvddrive --medium $iso
& $vbm modifyvm NEXUS --boot1 dvd --boot2 disk --boot3 none --boot4 none
Write-Output "ISO_ATTACHED"
& $vbm startvm NEXUS --type gui
Write-Output "VM_STARTED"
Start-Sleep -Seconds 25
& $vbm controlvm NEXUS screenshotpng "C:\Users\Salles\AppData\Local\Temp\opencode\vm-test\PHASE3_AUTOBOOT_25s.png"
Write-Output "SHOT25_OK"
Start-Sleep -Seconds 45
& $vbm controlvm NEXUS screenshotpng "C:\Users\Salles\AppData\Local\Temp\opencode\vm-test\PHASE3_AUTOBOOT_70s.png"
Write-Output "SHOT70_OK"
Start-Sleep -Seconds 45
& $vbm controlvm NEXUS screenshotpng "C:\Users\Salles\AppData\Local\Temp\opencode\vm-test\PHASE3_AUTOBOOT_115s.png"
Write-Output "SHOT115_OK"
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
