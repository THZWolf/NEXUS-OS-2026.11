$ErrorActionPreference = "Stop"
$vbm = "C:\Program Files\Oracle\\VBoxManage.exe"
& $vbm startvm NEXUS --type gui
Write-Output "VM_NEXUS_STARTED"
Start-Sleep -Seconds 20
& $vbm controlvm NEXUS screenshotpng "C:\Users\Salles\AppData\Local\Temp\opencode\vm-test\PHASE3_20s.png"
Write-Output "SHOT20_OK"
