#!/bin/sh
# Extract the live rootfs squashfs from the booted (repaired) ISO and dump
# every authentication-relevant file for inspection. Read-only.
set -u
ISO="$HOME/nexu-vm.iso"
WORK=/tmp/nexu-auth-inspect
rm -rf "$WORK"
mkdir -p "$WORK/mnt" "$WORK/rootfs"
mount -o loop,ro "$ISO" "$WORK/mnt" || exit 1

echo "=== squashfs present ==="
ls -la "$WORK/mnt/live/" | head -8

cp "$WORK/mnt/live/filesystem.squashfs" "$WORK/filesystem.squashfs"
umount "$WORK/mnt"

echo "=== extracting squashfs ==="
unsquashfs -q -d "$WORK/rootfs" "$WORK/filesystem.squashfs" >/dev/null && echo extracted
R="$WORK/rootfs"

echo "=== which display manager ==="
ls "$R/etc/systemd/system/display-manager.service" 2>/dev/null || echo "no display-manager.service symlink"
readlink "$R/etc/systemd/system/display-manager.service" 2>/dev/null
ls "$R/etc/systemd/system/multi-user.target.wants" 2>/dev/null | head -10
ls "$R/usr/bin" 2>/dev/null | grep -E '^(sddm|lightdm|gdm|ly)$' || echo "no known DM binary in /usr/bin (maybe live boots straight to XFCE?)"

echo "=== /etc/passwd ==="
cat "$R/etc/passwd" 2>/dev/null | grep -vE 'nologin|false' || cat "$R/etc/passwd" 2>/dev/null

echo "=== /etc/shadow (user,hash-prefix only) ==="
while IFS=: read -r user hash rest; do
    case "$hash" in
        '*') printf '%-16s * (locked w/ no password)\n' "$user" ;;
        '!'|'!!'*|'!') printf '%-16s %s (locked)\n' "$user" "$(printf '%.4s' "$hash")" ;;
        '')  printf '%-16s EMPTY password!\n' "$user" ;;
        '$1$'*|'$5$'*|'$6$'*|'$y$'*) printf '%-16s %s (has password hash)\n' "$user" "$(printf '%.4s' "$hash")" ;;
        *)   printf '%-16s %s\n' "$user" "$(printf '%.4s' "$hash")" ;;
    esac
done < "$R/etc/shadow" 2>/dev/null

echo "=== autologin configs ==="
for f in \
    "$R/etc/lightdm/lightdm.conf" \
    "$R/etc/sddm.conf" \
    "$R/etc/sddm.conf.d/"* \
    "$R/etc/lightdm/lightdm.conf.d/"* \
    "$R/usr/share/lightdm/lightdm.conf.d/"* \
    "$R/etc/gdm3/daemon.conf" \
    "$R/etc/gdm/custom.conf" \
    "$R/etc/live/config.conf" \
    "$R/etc/live/config.conf.d/"* ; do
    [ -f "$f" ] || continue
    echo "--- $f"
    grep -viE '^\s*(#|$)' "$f" | head -25
done

echo "=== sudoers ==="
grep -vE '^\s*(#|$)' "$R/etc/sudoers" 2>/dev/null
for f in "$R/etc/sudoers.d/"*; do [ -f "$f" ] && { echo "--- $f"; grep -vE '^\s*(#|$)' "$f"; }; done

echo "=== polkit ==="
ls "$R/etc/polkit-1/" 2>/dev/null
find "$R/etc/polkit-1" -type f 2>/dev/null | head -10 | while read -r f; do echo "--- $f"; grep -vE '^\s*(#|$)' "$f" | head -12; done

echo "=== nexus-svc / openjarvis ==="
grep -E 'nexus-svc|openjarvis|nexus' "$R/etc/passwd" || echo none

echo "=== postgres auth (pg_hba.conf) ==="
find "$R/etc/postgresql" "$R/var/lib/postgresql" -name 'pg_hba.conf' 2>/dev/null | head -3 | while read -r f; do echo "--- $f"; grep -vE '^\s*(#|$)' "$f"; done

echo "=== PAM common-auth ==="
grep -vE '^\s*(#|$)' "$R/etc/pam.d/common-auth" 2>/dev/null
