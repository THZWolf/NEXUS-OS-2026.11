#!/bin/sh
echo "=== AUTO/CONFIG ==="
cat /root/nexus-build/iso/auto/config
echo "=== SOURCES.LIST ==="
cat /root/nexus-build/iso/chroot/etc/apt/sources.list
echo "=== SOURCES.LIST.D ==="
ls -la /root/nexus-build/iso/chroot/etc/apt/sources.list.d/
for f in /root/nexus-build/iso/chroot/etc/apt/sources.list.d/*; do echo "--- $f"; cat "$f"; done
echo "SCRIPT_DONE"
