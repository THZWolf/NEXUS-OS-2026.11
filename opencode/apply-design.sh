#!/bin/sh
set -eu
SRC=/mnt/c/Users/Salles/AppData/Local/Temp/opencode/nexus-futuristic-design/index.html
cp -f "$SRC" /root/nexus-build/nexus-os/index.html
cp -f "$SRC" /root/nexus-build/iso/config/includes.chroot/opt/nexus-os/index.html
cmp -s "$SRC" /root/nexus-build/iso/config/includes.chroot/opt/nexus-os/index.html && echo COPY_OK
echo DESIGN_IN_SYNC
