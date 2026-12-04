#!/bin/sh
# Boot the repo-built NEXUS OS ISO in a detached KVM QEMU VM and expose the
# local services to the host for auth/service verification.
set -u
OUT=/mnt/c/Users/Salles/AppData/Local/Temp/opencode
ISO=$HOME/nexus-build/iso/NexusDesktopOS-Security-2026.11-amd64.hybrid.iso
BUILT=$HOME/nexus-build/iso

# locate the produced ISO defensively
if [ ! -f "$ISO" ]; then
    ISO=$(find "$BUILT" -maxdepth 2 -name '*.hybrid.iso' -not -name '*netinst*' -print -quit 2>/dev/null)
fi
if [ ! -f "$ISO" ]; then
    echo "built ISO not found in $BUILT"
    ls -la "$BUILT" 2>/dev/null
    exit 1
fi
echo "ISO: $ISO ($(stat -c %s "$ISO") bytes)"

# stop any running VM
pkill -f qemu-system-x86_64 2>/dev/null || true
sleep 1

rm -f "$OUT/nexu-vm-serial.log" "$OUT/nexu-vm-qemu.log" "$OUT/nexu-vm.pid"
setsid nohup qemu-system-x86_64 \
    -enable-kvm -m 1792 -smp 2 \
    -cdrom "$ISO" -boot order=d \
    -nic "user,hostfwd=tcp::8765-:8765,hostfwd=tcp::8766-:8766" \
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
