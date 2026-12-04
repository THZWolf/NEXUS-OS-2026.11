#!/bin/sh
set -eu
install -m 0755 /mnt/c/Users/Salles/AppData/Local/Temp/opencode/rsvg-shim /usr/bin/rsvg
ls -la /usr/bin/rsvg
/usr/bin/rsvg --version | head -2
echo RSVG_OK
echo "--- stage files ---"
ls /root/nexus-build/iso/.build/ 2>/dev/null | sort | tail -30
echo STAGE_LIST_DONE
