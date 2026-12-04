#!/bin/sh
R=/tmp/nexu-auth-inspect/rootfs

echo "=== NEXUS payload ==="
ls "$R/opt" 2>/dev/null
ls "$R/opt/nexus-os/core" 2>/dev/null | head -8
[ -f "$R/usr/local/bin/nexus-status.sh" ] && echo "nexus-status.sh present"

echo "=== nexus/openjarvis units shipped ==="
ls "$R/etc/systemd/system/" 2>/dev/null | grep -E 'nexus|openjarvis|open-eye|nexu'

echo "=== service symlinks (multi-user.wants) ==="
ls "$R/etc/systemd/system/multi-user.target.wants/" 2>/dev/null | grep -E 'nexus|open|lightdm|postgres|docker'

echo "=== guest agent / sshd ==="
[ -e "$R/usr/sbin/qemu-ga" ] && echo "qemu-ga present" || echo "no qemu-ga"
[ -e "$R/usr/sbin/sshd" ] && echo "sshd present" || echo "no sshd"

echo "=== live-config ==="
ls "$R/etc/live/" 2>/dev/null || echo "no /etc/live"
[ -d "$R/lib/live" ] && echo "/lib/live present"

echo "=== postgresql installed? ==="
ls "$R/etc/postgresql" 2>/dev/null || echo "no /etc/postgresql"
ls "$R/usr/lib/postgresql" 2>/dev/null || echo "no /usr/lib/postgresql"

echo "=== nexus-svc/openjarvis in shadow ==="
grep -E 'nexus-svc|openjarvis' "$R/etc/shadow" || echo none
