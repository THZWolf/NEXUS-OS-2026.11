#!/bin/sh
set -u
BUILD=$HOME/nexus-build

# Normalize CRLF -> LF on any executable script (first two bytes '#!'),
# skipping binary/large vendored trees.
find "$BUILD" \
    \( -name node_modules -o -name target -o -name .venv -o -name .git -o -name binary -o -name chroot -o -name cache \) -prune -o \
    -type f -exec sh -c 'if [ "$(head -c 2 "$1" 2>/dev/null)" = "#!" ]; then sed -i "s/\r\$//" "$1"; fi' _ {} \;

# clear any partial live-build output
rm -rf "$BUILD/iso/chroot" "$BUILD/iso/cache" "$BUILD/iso/binary" "$BUILD/iso/.lock"

# staging isn't a real repo; make `git submodule update --init` a no-op
cd "$BUILD" || exit 1
git init -q 2>/dev/null || true
rm -f "$BUILD/.gitmodules"
sh nexu-builder/build-iso.sh > /root/nexus-build/build.log 2>&1
rc=$?
echo "BUILD_RC=$rc"
echo "--- build.log tail ---"
tail -n 30 /root/nexus-build/build.log
