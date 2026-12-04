$ErrorActionPreference = "Stop"
$vbm = "C:\Program Files\Oracle\VBoxManage.exe"
& $vbm showvminfo NEXUS --machinereadable | Select-String -Pattern '^VMState='
& $vbm list runningvms
Write-Output "CHECK_DONE"
