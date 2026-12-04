#!/bin/sh
set -eu

BUILDER_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PROJECT_ROOT=$(CDPATH= cd -- "$BUILDER_DIR/.." && pwd)
ISO_DIR="$PROJECT_ROOT/iso"
OVERLAY_DIR="$BUILDER_DIR/overlay"
NEXUS_BUILD_COMMON="$BUILDER_DIR/lib/build-common.sh"
if [ ! -f "$NEXUS_BUILD_COMMON" ]; then
    echo "Missing build helper: $NEXUS_BUILD_COMMON" >&2
    exit 1
fi
. "$NEXUS_BUILD_COMMON"

nexus_require_root 'ISO build requires root: sudo sh ./nexu-builder/build-iso.sh [--configure]' || exit 1
nexus_require_amd64 'Build the x86_64 ISO on a native amd64 Debian host.' || exit 1

configure=0
if [ "${1:-}" = "--configure" ]; then
    configure=1
    shift
fi
if [ "$#" -ne 0 ]; then
    echo "Usage: build-iso.sh [--configure]" >&2
    exit 2
fi

if ! nexus_require_commands lb grep-aptavail mksquashfs unsquashfs sha256sum find install chmod cp python3; then
    exit 1
fi

PROFILE_FILE=${NEXU_PROFILE_FILE:-/root/.config/nexus-os/build-profile.json}
if [ "$configure" -eq 1 ]; then
    NEXUS_PROFILE_OUTPUT="$PROFILE_FILE" \
        PYTHONPATH="$PROJECT_ROOT/nexus-os${PYTHONPATH:+:$PYTHONPATH}" \
        python3 -m ui.installer_wizard
fi

if [ -n "${NEXU_REAL_MKSQUASHFS:-}" ]; then
    REAL_MKSQUASHFS=$NEXU_REAL_MKSQUASHFS
else
    REAL_MKSQUASHFS=$(command -v mksquashfs)
fi
export NEXU_REAL_MKSQUASHFS="$REAL_MKSQUASHFS"
chmod 0755 "$BUILDER_DIR/bin/mksquashfs"
PATH="$BUILDER_DIR/bin:$PATH"
export PATH

mkdir -p "$ISO_DIR/config/includes.chroot" "$ISO_DIR/config/hooks/live"
cp -a "$OVERLAY_DIR/." "$ISO_DIR/config/includes.chroot/"
install -d -m 0755 "$ISO_DIR/config/includes.chroot/opt/nexus-os"
cp -a "$PROJECT_ROOT/nexus-os/." "$ISO_DIR/config/includes.chroot/opt/nexus-os/"
rm -f -- \
    "$ISO_DIR/config/includes.chroot/opt/nexus-os/kali-tools.html" \
    "$ISO_DIR/config/includes.chroot/opt/nexus-os/kali-tools-data.js"
chmod 0755 \
    "$ISO_DIR/config/includes.chroot/opt/nexus-os/nexus_launch.py" \
    "$ISO_DIR/config/includes.chroot/opt/nexus-os/cleanup-docker.sh" \
    "$ISO_DIR/config/includes.chroot/opt/nexus-os/sanity-test.sh" \
    "$ISO_DIR/config/includes.chroot/usr/local/bin/nexus-openjarvis-chat"
chmod 0755 \
    "$ISO_DIR/config/includes.chroot/usr/local/bin/nexu-configure" \
    "$ISO_DIR/config/includes.chroot/usr/local/bin/nexu-import-data" \
    "$ISO_DIR/config/includes.chroot/usr/local/bin/nexu-avatar"
install -D -m 0644 "$PROJECT_ROOT/nexus-os/ai/personality.json" \
    "$ISO_DIR/config/includes.chroot/etc/nexus-os/personality.json"
rm -f "$ISO_DIR/config/includes.chroot/etc/nexus-os/build-profile.json"
if [ -f "$PROFILE_FILE" ]; then
    python3 "$BUILDER_DIR/apply-profile.py" "$PROFILE_FILE" \
        "$ISO_DIR/config/includes.chroot/etc/nexus-os"
fi
install -D -m 0755 "$BUILDER_DIR/overlay/usr/local/bin/nexu-status.sh" \
    "$ISO_DIR/config/includes.chroot/usr/local/bin/nexu-status.sh"
install -D -m 0644 "$PROJECT_ROOT/nexus-os/ui/dragon-mage.svg" \
    "$ISO_DIR/config/includes.chroot/usr/share/icons/hicolor/scalable/apps/nexus-dragon-mage.svg"
cp "$BUILDER_DIR/hooks/0500-nexus-services.hook.chroot" "$ISO_DIR/config/hooks/live/"
chmod 0755 "$ISO_DIR/config/hooks/live/0500-nexus-services.hook.chroot"

NEXU_BUILD_WRAPPED=1
export NEXU_BUILD_WRAPPED
sh "$ISO_DIR/build.sh"

filesystem=$(find "$ISO_DIR/binary" -type f -name '*.squashfs' -print -quit)
if [ -z "$filesystem" ]; then
    echo "The live-build output contains no SquashFS root filesystem." >&2
    exit 1
fi
metadata=$(unsquashfs -s "$filesystem")
printf '%s\n' "$metadata"
if ! nexus_verify_squashfs_metadata "$metadata"; then
    exit 1
fi

echo "Verified SquashFS format and block size; mksquashfs was invoked with zstd level 19."
