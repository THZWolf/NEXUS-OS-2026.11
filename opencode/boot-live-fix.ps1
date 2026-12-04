$ErrorActionPreference = 'Continue'
$vbm = 'C:\Program Files\Oracle\VBoxManage.exe'
$vm = 'NEXUS-NEW'
Start-Sleep -Seconds 3
& $vbm storageattach $vm --storagectl 'SATA' --port 0 --device 0 --type dvddrive --medium 'C:\Users\Salles\AppData\Local\Temp\opencode\NexusDesktopOS-Security-2026.11-amd64.hybrid.iso'
& $vbm storageattach $vm --storagectl 'AHCI 2' --port 1 --device 0 --type dvddrive --medium 'D:\submission.zip\NEXUS\iso\nexus-bootstrap.iso'
& $vbm modifyvm $vm --boot1 dvd --boot2 disk --boot3 none --boot4 none
& $vbm startvm $vm --type gui
Write-Output 'ok'
