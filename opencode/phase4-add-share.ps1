$ErrorActionPreference = "Stop"
$vbm = "C:\Program Files\Oracle\VBoxManage.exe"
$bootstrapDir = "D:\submission.zip\NEXUS\nexus-os\bootstrap"

# Adicionar shared folder para os scripts de instalacao
& $vbm sharedfolder add NEXUS-NEW --name nexus-bootstrap --hostpath $bootstrapDir --automount
Write-Output "SHARED_FOLDER_ADDED"

# Verificar estado da VM
& $vbm showvminfo NEXUS-NEW --machinereadable | Select-String -Pattern '^VMState='
