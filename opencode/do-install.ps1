$ErrorActionPreference = 'Continue'
$py = 'python'
$typer = 'C:\Users\Salles\AppData\Local\Temp\opencode\type-to-vm.py'

function Type-Text($t) { & $py $typer $t }
function Enter { & $py $typer --key 1c 9c }

# assume live desktop is up (or close). open terminal
& $py $typer --key 1d 38 14 b4 b8 9d
Start-Sleep -Seconds 5
# mount second CD and run installer
Type-Text 'sudo mkdir -p /mnt2 && sudo mount /dev/sr1 /mnt2 2>/dev/null || sudo mount /dev/sr0 /mnt2; sudo bash /mnt2/nexus-autoinstall.sh /dev/sda'
Start-Sleep -Seconds 1
Enter
Write-Output 'commands sent'
