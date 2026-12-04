$ErrorActionPreference = 'Continue'
$py = 'python'
$typer = 'C:\Users\Salles\AppData\Local\Temp\opencode\type-to-vm.py'

Start-Sleep -Seconds 90
& $py $typer --vm NEXUS --key 1d 38 14 b4 b8 9d
Start-Sleep -Seconds 5
& $py $typer --vm NEXUS 'sudo mount /dev/sdb2 /mnt && sudo mount /dev/sdb1 /mnt/boot/efi && sudo grub-install --target=i386-pc --boot-directory=/mnt/boot /dev/sdb && sudo grub-mkconfig -o /mnt/boot/grub/grub.cfg && echo GRUB_OK'
Start-Sleep -Seconds 1
& $py $typer --vm NEXUS --key 1c 9c
Write-Output 'sent'
