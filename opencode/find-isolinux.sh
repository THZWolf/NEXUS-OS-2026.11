#!/bin/sh
set -u
echo "=== dpkg syslinux-common ==="
dpkg -L syslinux-common 2>/dev/null | grep -i isolinux || true
echo "=== dpkg syslinux ==="
dpkg -L syslinux 2>/dev/null | grep -i isolinux || true
echo "=== apt policy isolinux ==="
apt-cache policy isolinux 2>/dev/null | head -12
echo "=== find real files ==="
find /usr/lib /usr/share -name 'isolinux.bin' -o -name 'ldlinux.c32' 2>/dev/null | head -20
echo "=== current links ==="
ls -la /usr/lib/syslinux/isolinux.bin /usr/share/live/build/bootloaders/isolinux/isolinux.bin 2>&1
echo DONE
