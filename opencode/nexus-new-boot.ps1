$ErrorActionPreference = "Stop"
$vbm = "C:\Program Files\Oracle\VBoxManage.exe"
$iso = "C:\Users\Salles\AppData\Local\Temp\opencode\NexusDesktopOS-Security-2026.11-amd64.hybrid.iso"

# Anexar ISO ao DVD da NEXUS-NEW
& $vbm storageattach NEXUS-NEW --storagectl SATA --port 0 --device 0 --type dvddrive --medium $iso
& $vbm modifyvm NEXUS-NEW --boot1 dvd --boot2 disk --boot3 none --boot4 none
Write-Output "ISO_ATTACHED_TO_NEXUS-NEW"

# Iniciar VM com GUI
& $vbm startvm NEXUS-NEW --type gui
Write-Output "VM_NEXUS-NEW_STARTED"
Start-Sleep -Seconds 25
& $vbm controlvm NEXUS-NEW screenshotpng "C:\Users\Salles\AppData\Local\Temp\opencode\vm-test\NEXUS-NEW_BOOT_25s.png"
Write-Output "SHOT25_OK"
