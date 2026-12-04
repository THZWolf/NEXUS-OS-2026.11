$ErrorActionPreference = "Stop"
$vbm = "C:\Program Files\Oracle\VBoxManage.exe"
& $vbm createvm --name "NEXUS-NEW" --ostype Linux --register
& $vbm modifyvm "NEXUS-NEW" --memory 2048 --cpus 2 --firmware bios --boot1 dvd --boot2 disk --boot3 none --boot4 none --ioapic on --apic on --acpi on
& $vbm storagectl "NEXUS-NEW" --name SATA --add sata --controller IntelAhci --portcount 2 --bootable on
$dir = "C:\Users\Salles\VirtualBox VMs\NEXUS-NEW"
New-Item -ItemType Directory -Force -Path $dir | Out-Null
& $vbm createmedium disk --filename (Join-Path $dir "NEXUS-NEW.vdi") --size 20480 --format VDI --variant Standard
& $vbm storageattach "NEXUS-NEW" --storagectl SATA --port 1 --device 0 --type hdd --medium (Join-Path $dir "NEXUS-NEW.vdi")
Write-Output "BOX_CREATED"
& $vbm list vms
Write-Output "BOX_DONE"
