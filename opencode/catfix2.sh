#!/bin/sh
echo "=== SOURCES.LIST (now) ==="
cat /root/nexus-build/iso/chroot/etc/apt/sources.list
echo "=== LIST.D (now) ==="
ls -la /root/nexus-build/iso/chroot/etc/apt/sources.list.d/
for f in /root/nexus-build/iso/chroot/etc/apt/sources.list.d/*; do echo "--- $f"; cat "$f"; done
echo "SCRIPT_DONE"
