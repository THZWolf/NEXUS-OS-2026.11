#!/bin/sh
for m in /root/nexus-build/iso/chroot/dev/pts /root/nexus-build/iso/chroot/dev/shm /root/nexus-build/iso/chroot/proc /root/nexus-build/iso/chroot/sys /root/nexus-build/iso/chroot/dev; do
    umount "$m" 2>/dev/null || true
done
rm -rf /root/nexus-build
if [ -d /root/nexus-build ]; then echo "still exists"; else echo "cleaned OK"; fi
