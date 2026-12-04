Get-ChildItem -Path "C:\Users\Salles\AppData\Local\Temp\opencode\vm-test" -File | Select-Object -ExpandProperty Name
Write-Output "---"
& "C:\Program Files\Oracle\VBoxManage.exe" list vms
Write-Output "---"
& "C:\Program Files\Oracle\VBoxManage.exe" showvminfo NEXUS --machinereadable | Select-String -Pattern 'VMState='
Write-Output DONE
