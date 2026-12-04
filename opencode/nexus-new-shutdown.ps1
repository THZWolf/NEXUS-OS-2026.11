$ErrorActionPreference = "Stop"
$vbm = "C:\Program Files\Oracle\VBoxManage.exe"
& $vbm controlvm NEXUS-NEW acpipowerbutton
Write-Output "ACPI_SENT_TO_NEXUS-NEW"
Start-Sleep -Seconds 10
& $vbm showvminfo NEXUS-NEW --machinereadable | Select-String -Pattern '^VMState='
