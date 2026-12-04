$ErrorActionPreference = 'Continue'
$vbm = 'C:\Program Files\Oracle\VBoxManage.exe'
$vm = 'NEXUS-NEW'
Start-Sleep -Seconds 3
& $vbm storagectl $vm --name 'SATA' --bootable on
& $vbm storageattach $vm --storagectl 'SATA' --port 0 --device 0 --type dvddrive --medium 'C:\Users\Salles\AppData\Local\Temp\opencode\NexusDesktopOS-Security-2026.11-amd64.hybrid.iso'
& $vbm modifyvm $vm --boot1 dvd --boot2 disk --boot3 none --boot4 none
& $vbm startvm $vm --type gui
Write-Output 'ok'
