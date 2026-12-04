$ErrorActionPreference = 'Continue'
$py = 'python'
$typer = 'C:\Users\Salles\AppData\Local\Temp\opencode\type-to-vm.py'

function Type-Text($t) { & $py $typer $t }
function Enter { & $py $typer --key 1c 9c }

Start-Sleep -Seconds 90
# open terminal
& $py $typer --key 1d 38 14 b4 b8 9d
Start-Sleep -Seconds 5
Type-Text 'sudo mount /dev/sda2 /mnt && sudo mount /dev/sda1 /mnt/boot/efi && sudo grub-install --target=i386-pc --boot-directory=/mnt/boot /dev/sda && sudo grub-mkconfig -o /mnt/boot/grub/grub.cfg && echo GRUB_OK'
Start-Sleep -Seconds 1
Enter
Write-Output 'sent'
