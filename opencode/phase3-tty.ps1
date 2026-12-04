$ErrorActionPreference = "Stop"
$vbm = "C:\Program Files\Oracle\VBoxManage.exe"
# Ctrl+Alt+F2 para TTY2
& $vbm controlvm NEXUS keyboardputscancode 1d 38 3c bc b8 9d
Start-Sleep -Seconds 3
& $vbm controlvm NEXUS screenshotpng "C:\Users\Salles\AppData\Local\Temp\opencode\vm-test\PHASE3_TTY2.png"
Write-Output "TTY2_OK"
# Voltar para TTY1 (Ctrl+Alt+F1)
& $vbm controlvm NEXUS keyboardputscancode 1d 38 3b bc b8 9d
Start-Sleep -Seconds 2
& $vbm controlvm NEXUS screenshotpng "C:\Users\Salles\AppData\Local\Temp\opencode\vm-test\PHASE3_TTY1.png"
Write-Output "TTY1_OK"
