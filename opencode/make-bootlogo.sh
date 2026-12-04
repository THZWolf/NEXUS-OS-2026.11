#!/bin/sh
set -eu
cd /root/nexus-build/iso/binary/isolinux
: | cpio -o -H newc > bootlogo
ls -la bootlogo
echo BOOTLOGO_OK
