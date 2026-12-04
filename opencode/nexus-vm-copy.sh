#!/bin/sh
set -u
OUT=/mnt/c/Users/Salles/AppData/Local/Temp/opencode

# stop the stuck VM
if [ -f "$OUT/nexu-vm.pid" ]; then
    kill "$(cat "$OUT/nexu-vm.pid")" 2>/dev/null && echo "stopped old qemu"
fi
pkill -f 'qemu-system-x86_64' 2>/dev/null
sleep 1

echo "=== disk space ==="
df -h / | tail -1

ISO_SRC="/mnt/d/submission.zip/NEXUS/iso/NexusDesktopOS-Security-2026.11-amd64.hybrid.iso"
ISO_DST="$HOME/nexu-vm.iso"
if [ ! -f "$ISO_DST" ] || [ "$(stat -c %s "$ISO_DST")" != "$(stat -c %s "$ISO_SRC")" ]; then
    echo "copying ISO to native WSL filesystem..."
    time cp "$ISO_SRC" "$ISO_DST"
fi
echo "dst size: $(stat -c %s "$ISO_DST")"

echo "=== isolinux contents ==="
mkdir -p /mnt/nexu-loop
mount -o loop,ro "$ISO_DST" /mnt/nexu-loop 2>/dev/null && {
    ls -la /mnt/nexu-loop/isolinux/ | head -15
    umount /mnt/nexu-loop
} || echo "loop mount failed (no loop support?)"
