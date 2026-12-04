$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$targetBat = Join-Path $scriptDir "NEXUS-VM-Launcher.bat"
$desktop = [Environment]::GetFolderPath("Desktop")
$shortcutPath = Join-Path $desktop "NEXUS-NEW VM.lnk"

if (-not (Test-Path $targetBat)) {
    throw "Launcher nao encontrado: $targetBat"
}

$wsh = New-Object -ComObject WScript.Shell
$shortcut = $wsh.CreateShortcut($shortcutPath)
$shortcut.TargetPath = $targetBat
$shortcut.WorkingDirectory = $scriptDir
$shortcut.Description = "Iniciar VM NEXUS-NEW (NEXUS OS 2026.11)"
$shortcut.IconLocation = "C:\Program Files\Oracle\VirtualBox\VirtualBox.exe,0"
$shortcut.Save()

Write-Output "Atalho criado: $shortcutPath"
