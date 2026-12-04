$nv = 'C:\Users\Salles\VirtualBox VMs\NEXUS-NEW\NEXUS-NEW.nvram'
if (Test-Path $nv) {
    Rename-Item $nv ($nv + '.bak') -Force
    Write-Output 'renamed'
} else {
    Write-Output 'not found'
}
