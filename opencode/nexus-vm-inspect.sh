#!/bin/sh
set -u
ISO_DIR=/mnt/d/submission.zip/NEXUS/iso
mkdir -p /mnt/nexu-loop

check() {
    name="$1"
    iso="$2"
    echo "=== $name ==="
    if mount -o loop,ro "$iso" /mnt/nexu-loop 2>/dev/null; then
        echo "-- ldlinux.c32 anywhere:"
        find /mnt/nexu-loop -name 'ldlinux.c32' 2>/dev/null || true
        echo "-- all .c32 files:"
        find /mnt/nexu-loop -name '*.c32' 2>/dev/null || true
        echo "-- isolinux dir:"
        ls /mnt/nexu-loop/isolinux/ 2>/dev/null || echo "no /isolinux"
        echo "-- root listing:"
        ls /mnt/nexu-loop/ 2>/dev/null
        umount /mnt/nexu-loop
    else
        echo "loop mount failed"
    fi
}

check "main 2026.11 hybrid" "$ISO_DIR/NexusDesktopOS-Security-2026.11-amd64.hybrid.iso"
check "repaired variant"    "$ISO_DIR/NexusDesktopOS-Security-2026.11-amd64.hybrid.repaired.iso"
