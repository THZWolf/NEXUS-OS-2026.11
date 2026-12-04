#!/bin/sh
set -eu
sh /mnt/c/Users/Salles/AppData/Local/Temp/opencode/nexus-stage-build.sh
mkdir -p /root/nexus-build/iso/binary/isolinux
: | cpio -o -H newc > /root/nexus-build/iso/binary/isolinux/bootlogo
cd /root/nexus-build
git init -q 2>/dev/null || true
sh iso/build.sh > /root/nexus-build/build.log 2>&1
rc=$?
echo "FINAL_BUILD_RC=$rc"
tail -40 /root/nexus-build/build.log
exit $rc
