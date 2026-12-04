$ErrorActionPreference = "Stop"
$vbm = "C:\Program Files\Oracle\VBoxManage.exe"
& $vbm controlvm NEXUS-NEW poweroff
Write-Output "POWERED_OFF_NEXUS-NEW"
Start-Sleep -Seconds 5
& $vbm showvminfo NEXUS-NEW --machinereadable | Select-String -Pattern '^VMState='
