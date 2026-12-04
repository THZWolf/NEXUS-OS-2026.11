#!/bin/bash
set -e
WORK=/mnt/d/submission.zip/NEXUS/.iso-inject
SQ=/root/nexus-sq/filesystem.squashfs.new
ORIG='/mnt/d/submission.zip/NEXUS/iso/NexusDesktopOS-Security-2026.11-amd64.hybrid.iso'
OUT='/mnt/d/submission.zip/NEXUS/iso/NexusDesktopOS-Security-2026.11-amd64.hybrid.autoinstall.iso'
rm -f "$OUT"
xorriso -indev "$ORIG" \
  -outdev "$OUT" \
  -boot_image any keep \
  -map "$WORK/nexus-bootstrap" /nexus-bootstrap \
  -map "$SQ" /live/filesystem.squashfs \
  -commit -eject all 2>&1 | tail -15
ls -lh "$OUT"
