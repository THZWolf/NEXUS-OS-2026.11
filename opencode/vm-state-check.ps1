$ErrorActionPreference = "Stop"
$vbm = "C:\Program Files\Oracle\VBoxManage.exe"
& $vbm showvminfo NEXUS --machinereadable | Select-String -Pattern '^VMState='
& $vbm showvminfo NEXUS-NEW --machinereadable | Select-String -Pattern '^VMState='
Write-Output "CHECK_DONE"
