#!/bin/sh
set -u
iso=/root/nexus-build/iso/NexusDesktopOS-Security-2026.11-amd64.hybrid.iso
log=/tmp/nexu-qemu-serial2.log
rm -f "$log"
timeout --signal=TERM --kill-after=10s 180s \
    qemu-system-x86_64 \
    -machine q35 -accel tcg -m 1536 -smp 2 \
    -cdrom "$iso" -boot order=d -display none \
    -serial "file:$log" -monitor none -no-reboot -vga none -nographic
rc=$?
echo "QEMU_RC=$rc"
echo "LOG_SIZE=$(wc -c < "$log" 2>/dev/null || echo MISSING)"
echo "===== SERIAL LOG ====="
cat "$log"
echo "===== END ====="
exit 0
