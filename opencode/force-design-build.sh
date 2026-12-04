#!/bin/sh
set -eu
SRC=/mnt/c/Users/Salles/AppData/Local/Temp/opencode/nexus-futuristic-design/index.html
cp -f "$SRC" /root/nexus-build/iso/chroot/opt/nexus-os/index.html
cp -f "$SRC" /root/nexus-build/iso/config/includes.chroot/opt/nexus-os/index.html
cp -f "$SRC" /root/nexus-build/nexus-os/index.html
rm -rf /root/nexus-build/iso/binary
rm -f /root/nexus-build/iso/.build/binary_* /root/nexus-build/iso/.lock
echo FORCED_BINARY_REBUILD
ls -la /root/nexus-build/iso/chroot/opt/nexus-os/index.html
echo FORCE_OK
