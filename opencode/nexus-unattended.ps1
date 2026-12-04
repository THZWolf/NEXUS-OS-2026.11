$ErrorActionPreference = 'Stop'
$vbm = 'C:\Program Files\Oracle\VBoxManage.exe'
$iso = 'D:\submission.zip\NEXUS\iso\NexusDesktopOS-Security-2026.11-amd64.hybrid.iso'
if (-not (Test-Path $iso)) { throw "ISO not found: $iso" }

& $vbm unattended install 'NEXUS-NEW' `
  --iso=$iso `
  --user=nexus `
  --user-password=nexus `
  --full-user-name='NEXUS User' `
  --hostname=nexus-vm.local `
  --no-install-additions `
  --locale=pt_BR `
  --country=BR `
  --time-zone=America/Sao_Paulo `
  --start-vm=gui

if ($LASTEXITCODE -ne 0) { throw "VBoxManage unattended install failed with exit code $LASTEXITCODE" }
Write-Output 'UNATTENDED_DONE'
