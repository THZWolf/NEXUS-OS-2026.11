#!/bin/bash
set -e
SRC=/root/nexus-iso-rebuild
OUT='/mnt/d/submission.zip/NEXUS/iso/NexusDesktopOS-Security-2026.11-amd64.hybrid.autoinstall.iso'
rm -f "$OUT"
rm -f "$SRC/isolinux/boot.cat"

xorriso -as mkisofs \
  -V 'NEXUS_DESKTOPOS_SEC' \
  -r -J -joliet-long -l \
  -iso-level 3 \
  -partition_offset 0 \
  -isohybrid-mbr /usr/lib/ISOLINUX/isohdpfx.bin \
  -partition_cyl_align off \
  --mbr-force-bootable \
  -iso_mbr_part_type 0x17 \
  -c /isolinux/boot.cat \
  -b /isolinux/isolinux.bin \
  -no-emul-boot \
  -boot-load-size 4 \
  -boot-info-table \
  -boot_image isolinux dir=/isolinux \
  -o "$OUT" \
  "$SRC" 2>&1 | tail -20
ls -lh "$OUT"
