#!/bin/sh
ISO='/mnt/d/submission.zip/NEXUS/iso/NexusDesktopOS-Security-2026.11-amd64.hybrid.iso'
OUT=/mnt/c/Users/Salles/AppData/Local/Temp/opencode

echo "=== A. headless, foreground, 8s ==="
timeout 8 qemu-system-x86_64 -enable-kvm -m 2048 -smp 2 \
    -cdrom "$ISO" -boot order=d -display none \
    -serial "file:$OUT/nexu-fg.log" 2>"$OUT/nexu-fg.err"
echo "rc=$?"
echo "--- stderr ---"
cat "$OUT/nexu-fg.err"
echo "--- serial bytes ---"
wc -c < "$OUT/nexu-fg.log" 2>/dev/null || echo "no serial log"

echo "=== B. gtk display, foreground, 8s ==="
timeout 8 qemu-system-x86_64 -enable-kvm -m 2048 -smp 2 \
    -cdrom "$ISO" -boot order=d 2>"$OUT/nexu-gtk.err"
echo "rc=$?"
echo "--- stderr ---"
cat "$OUT/nexu-gtk.err"
