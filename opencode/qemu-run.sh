#!/bin/sh
set -u
iso=/root/nexus-build/iso/NexusDesktopOS-Security-2026.11-amd64.hybrid.iso
log=/tmp/nexu-qemu-serial.log
rm -f "$log"
timeout --signal=TERM --kill-after=10s 150s \
    qemu-system-x86_64 \
    -machine q35 -accel tcg -m 2048 -smp 2 \
    -cdrom "$iso" -boot order=d -display none \
    -serial "file:$log" -monitor none -no-reboot
rc=$?
echo "QEMU_RC=$rc"
echo "LOG_SIZE=$(wc -c < $log 2>/dev/null || echo MISSING)"
echo "===== SERIAL LOG ====="
cat "$log"
echo "===== END ====="
exit 0
