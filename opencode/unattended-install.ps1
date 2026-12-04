$ErrorActionPreference = "Stop"
$vbm = "C:\Program Files\Oracle\VBoxManage.exe"

& $vbm unattended install NEXUS-NEW ^
--iso="C:\Users\Salles\AppData\Local\Temp\opencode\NexusDesktopOS-Security-2026.11-amd64.hybrid.iso" ^
--user="nexus" ^
--user-password="nexus" ^
--admin-password="nexus" ^
--full-user-name="NEXUS User" ^
--key="NEXUS-2026-11" ^
--install-additions

Write-Output "UNATTENDED_INSTALL_RESULT"