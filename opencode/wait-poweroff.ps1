$ErrorActionPreference = "Stop"
$vbm = "C:\Program Files\Oracle\VBoxManage.exe"
$deadline = (Get-Date).AddMinutes(3)
while ((Get-Date) -lt $deadline) {
    $s = (& $vbm showvminfo NEXUS --machinereadable | Select-String -Pattern '^VMState=').Line
    if ($s -match 'poweroff') { Write-Output "VM_POWERED_OFF"; break }
    Start-Sleep -Seconds 10
}
(& $vbm showvminfo NEXUS --machinereadable | Select-String -Pattern '^VMState=')
Write-Output "WAIT_DONE"
