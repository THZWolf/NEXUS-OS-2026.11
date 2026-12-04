#!/bin/sh
set -u
for f in live.cfg isolinux.cfg menu.cfg stdmenu.cfg; do
    echo "===== $f ====="
    cat "/root/nexus-build/iso/binary/isolinux/$f" 2>&1 || true
done
echo "===== live files ====="
ls -la /root/nexus-build/iso/binary/live/
echo DONE
