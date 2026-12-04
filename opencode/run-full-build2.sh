#!/bin/sh
set -eu
echo "STAGE_START"
sh /mnt/c/Users/Salles/AppData/Local/Temp/opencode/nexus-stage-build.sh
echo "STAGE_DONE"
mkdir -p /root/nexus-build/iso/binary/isolinux
cd /root/nexus-build/iso/binary/isolinux
: | cpio -o -H newc > bootlogo
echo "BOOTLOGO_OK"
cd /root/nexus-build
sh nexu-builder/build-iso.sh > /root/nexus-build/build.log 2>&1
rc=$?
echo "FINAL_BUILD_RC=$rc"
tail -40 /root/nexus-build/build.log
exit $rc
