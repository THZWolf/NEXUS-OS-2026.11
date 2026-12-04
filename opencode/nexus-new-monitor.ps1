$ErrorActionPreference = "Stop"
$vbm = "C:\Program Files\Oracle\VBoxManage.exe"
& $vbm showvminfo NEXUS-NEW --machinereadable | Select-String -Pattern '^VMState='
Start-Sleep -Seconds 30
& $vbm controlvm NEXUS-NEW screenshotpng "C:\Users\Salles\AppData\Local\Temp\opencode\vm-test\NEXUS-NEW_BOOT_55s.png"
Write-Output "SHOT55_OK"
Start-Sleep -Seconds 30
& $vbm controlvm NEXUS-NEW screenshotpng "C:\Users\Salles\AppData\Local\Temp\opencode\vm-test\NEXUS-NEW_BOOT_85s.png"
Write-Output "SHOT85_OK"
& $vbm showvminfo NEXUS-NEW --machinereadable | Select-String -Pattern '^VMState='
