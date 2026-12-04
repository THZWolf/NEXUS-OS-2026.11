$ErrorActionPreference = "Stop"
$vbm = "C:\Program Files\Oracle\VBoxManage.exe"
$iso = "C:\Users\Salles\AppData\Local\Temp\opencode\NexusDesktopOS-Security-2026.11-amd64.hybrid.iso"

# Garantir que a ISO esteja anexada
& $vbm storageattach NEXUS-NEW --storagectl SATA --port 0 --device 0 --type dvddrive --medium $iso
& $vbm modifyvm NEXUS-NEW --boot1 dvd --boot2 disk --boot3 none --boot4 none
Write-Output "ISO_ATTACHED_TO_NEXUS-NEW"

# Iniciar VM
& $vbm startvm NEXUS-NEW --type gui
Write-Output "VM_NEXUS-NEW_STARTED"

# Aguardar o boot da ISO (tela de login do live system)
Start-Sleep -Seconds 30

# Enviar comandos de instalacao via teclado
# O live system deve chegar a um prompt de shell
Write-Output "SENDING_INSTALL_COMMANDS..."

# Bloco 1: Montar CDROM e iniciar instalacao
& $vbm keyboardputstring NEXUS-NEW "mount /dev/cdrom /mnt 2>/dev/null || mount /dev/sr0 /mnt 2>/dev/null || true"
Start-Sleep -Seconds 2
& $vbm keyboardputstring NEXUS-NEW "`n"
Start-Sleep -Seconds 3

# Bloco 2: Listar conteudo do CDROM
& $vbm keyboardputstring NEXUS-NEW "ls /mnt/"
Start-Sleep -Seconds 2
& $vbm keyboardputstring NEXUS-NEW "`n"
Start-Sleep -Seconds 3

# Bloco 3: Iniciar instalacao automatizada
& $vbm keyboardputstring NEXUS-NEW "sh /mnt/nexus-os/bootstrap/nexus-autoinstall.sh /dev/sda"
Start-Sleep -Seconds 2
& $vbm keyboardputstring NEXUS-NEW "`n"
Start-Sleep -Seconds 30

Write-Output "INSTALL_COMMANDS_SENT"
Write-Output "Acompanhe a instalacao na tela da VM NEXUS-NEW."
