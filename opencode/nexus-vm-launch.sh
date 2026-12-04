#!/bin/sh
# Copy the repaired NEXUS ISO to the native WSL filesystem and boot it in a
# detached, KVM-accelerated QEMU VM (serial log + monitor for verification).
set -u
OUT=/mnt/c/Users/Salles/AppData/Local/Temp/opencode
ISO_SRC="/mnt/d/submission.zip/NEXUS/iso/NexusDesktopOS-Security-2026.11-amd64.hybrid.repaired.iso"
ISO_DST="$HOME/nexu-vm.iso"

if [ "$(stat -c %s "$ISO_DST" 2>/dev/null)" != "$(stat -c %s "$ISO_SRC")" ]; then
    echo "copying repaired ISO to native filesystem..."
    cp "$ISO_SRC" "$ISO_DST" || exit 1
fi
echo "dst size: $(stat -c %s "$ISO_DST")"

rm -f "$OUT/nexu-vm-serial.log" "$OUT/nexu-vm-qemu.log" "$OUT/nexu-vm.pid"
setsid nohup qemu-system-x86_64 \
    -enable-kvm -m 1792 -smp 2 \
    -cdrom "$ISO_DST" -boot order=d \
    -serial "file:$OUT/nexu-vm-serial.log" \
    -monitor "tcp:127.0.0.1:4444,server,nowait" \
    > "$OUT/nexu-vm-qemu.log" 2>&1 < /dev/null &
sleep 3

qpid=$(ps -eo pid,comm | awk '$2 ~ /^qemu-system/ {print $1; exit}')
if [ -n "$qpid" ]; then
    echo "$qpid" > "$OUT/nexu-vm.pid"
    echo "qemu alive pid $qpid"
else
    echo "qemu DIED immediately:"
    cat "$OUT/nexu-vm-qemu.log"
    exit 1
fi
