#!/bin/sh
R=/tmp/nexu-auth-inspect/rootfs
echo "=== VM /opt/nexus-os/core ==="
ls "$R/opt/nexus-os/core" 2>/dev/null
echo "=== VM multi-user.target.wants (all) ==="
ls "$R/etc/systemd/system/multi-user.target.wants/" 2>/dev/null
echo "=== VM lightdm wants ==="
ls "$R/etc/systemd/system/display-manager.service" 2>/dev/null
