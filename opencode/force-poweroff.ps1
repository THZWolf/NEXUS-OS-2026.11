$ErrorActionPreference = "Stop"
$vbm = "C:\Program Files\Oracle\VBoxManage.exe"
& $vbm controlvm NEXUS poweroff
Write-Output "POWERED_OFF_SENT"
Start-Sleep -Seconds 8
(& $vbm showvminfo NEXUS --machinereadable | Select-String -Pattern '^VMState=')
Write-Output "DONE"
