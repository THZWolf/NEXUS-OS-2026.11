$ErrorActionPreference = "Stop"
$vbm = "C:\Program Files\Oracle\VBoxManage.exe"
& $vbm startvm NEXUS --type gui
Write-Output "VM_STARTED"
Start-Sleep -Seconds 25
& $vbm controlvm NEXUS screenshotpng "C:\Users\Salles\AppData\Local\Temp\opencode\vm-test\FINAL_25s.png"
Write-Output "SHOT25_OK"
Start-Sleep -Seconds 45
& $vbm controlvm NEXUS screenshotpng "C:\Users\Salles\AppData\Local\Temp\opencode\vm-test\FINAL_70s.png"
Write-Output "SHOT70_OK"
Start-Sleep -Seconds 45
& $vbm controlvm NEXUS screenshotpng "C:\Users\Salles\AppData\Local\Temp\opencode\vm-test\FINAL_115s.png"
Write-Output "SHOT115_OK"
& $vbm controlvm NEXUS acpipowerbutton
Write-Output "ACPI_SHOWN"
$deadline = (Get-Date).AddSeconds(150)
while ((Get-Date) -lt $deadline) {
    $s = (& $vbm showvminfo NEXUS --machinereadable | Select-String -Pattern '^VMState=').Line
    if ($s -match 'poweroff') { break }
    Start-Sleep -Seconds 5
}
(& $vbm showvminfo NEXUS --machinereadable | Select-String -Pattern '^VMState=')
Write-Output "FINAL_CYCLE_DONE"
