$vbm = "C:\Program Files\Oracle\VBoxManage.exe"
& $vbm controlvm NEXUS poweroff 2>$null
Start-Sleep -Seconds 3
& $vbm storagectl NEXUS --name SATA --add sata --controller IntelAhci --portcount 2 --bootable on
$vdi = "C:\Users\Salles\VirtualBox VMs\NEXUS\NEXUS-root.vdi"
if (-not (Test-Path $vdi)) {
    & $vbm createmedium disk --filename $vdi --size 20480 --format VDI --variant Standard
}
& $vbm storageattach NEXUS --storagectl SATA --port 1 --device 0 --type hdd --medium $vdi
Write-Output "--- STORAGE ---"
& $vbm showvminfo NEXUS --machinereadable | Select-String -Pattern 'VMState=|storagecontroller|SATA|NEXUS-root'
Write-Output "STORAGE_DONE"
