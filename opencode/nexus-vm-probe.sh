#!/bin/sh
echo "user: $(id -un) uid=$(id -u)"
echo "kvm: $(test -e /dev/kvm && echo yes || echo no)"
echo "qemu: $(qemu-system-x86_64 --version 2>/dev/null | head -1)"
echo "display: WAYLAND_DISPLAY=${WAYLAND_DISPLAY:-none} DISPLAY=${DISPLAY:-none}"
echo "XDG_RUNTIME_DIR=${XDG_RUNTIME_DIR:-none}"
ls -la "${XDG_RUNTIME_DIR:-/nonexistent}"/wayland-* 2>/dev/null | head -3
iso="/mnt/d/submission.zip/NEXUS/iso/NexusDesktopOS-Security-2026.11-amd64.hybrid.iso"
if [ -f "$iso" ]; then echo "iso OK: $(stat -c %s "$iso") bytes"; else echo "iso MISSING at $iso"; fi
echo "temp writable: $(touch /tmp/nexu-probe.$$ && echo yes && rm -f /tmp/nexu-probe.$$)"
echo "free mem: $(free -m | awk '/Mem:/{print $2\" MB total, \"$7\" MB available\"}')"
