#!/bin/bash
set -e
WORK=/mnt/d/submission.zip/NEXUS/.iso-inject
rm -rf "$WORK" && mkdir -p "$WORK/nexus-bootstrap" "$WORK/isolinux"
cp -r /mnt/d/submission.zip/NEXUS/nexus-os/bootstrap/* "$WORK/nexus-bootstrap/"
cp /mnt/d/submission.zip/NEXUS/nexus-os/nexus_firstboot.py "$WORK/nexus-bootstrap/" 2>/dev/null || true
cat > "$WORK/isolinux/isolinux.cfg" << 'CFG'
include menu.cfg
default vesamenu.c32
prompt 0
timeout 1
CFG
echo ok
