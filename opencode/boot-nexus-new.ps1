$ErrorActionPreference = 'Continue'
$vbm = 'C:\Program Files\Oracle\VBoxManage.exe'
Start-Sleep -Seconds 3
& $vbm storageattach 'NEXUS' --storagectl 'SATA' --port 1 --device 0 --type hdd --medium none
& $vbm storageattach 'NEXUS-NEW' --storagectl 'SATA' --port 0 --device 0 --type dvddrive --medium emptydrive
& $vbm modifyvm 'NEXUS-NEW' --boot1 disk --boot2 none --boot3 none --boot4 none
& $vbm startvm 'NEXUS-NEW' --type gui
Write-Output 'ok'
