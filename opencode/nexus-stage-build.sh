#!/bin/sh
# Stage a clean native-WSL copy of the NEXUS source for a live-build ISO.
set -eu
SRC=/mnt/d/submission.zip/NEXUS
BUILD=$HOME/nexus-build

# stop any running test VM to free memory
if [ -f /mnt/c/Users/Salles/AppData/Local/Temp/opencode/nexu-vm.pid ]; then
    kill "$(cat /mnt/c/Users/Salles/AppData/Local/Temp/opencode/nexu-vm.pid)" 2>/dev/null || true
fi
pkill -f qemu-system-x86_64 2>/dev/null || true
sleep 1

rm -rf "$BUILD"
mkdir -p "$BUILD/iso" "$BUILD/third_party"

cp -a "$SRC/nexus-os" "$BUILD/nexus-os"
cp -a "$SRC/nexu-builder" "$BUILD/nexu-builder"
cp -a "$SRC/third_party/godseye" "$BUILD/third_party/godseye"
cp -a "$SRC/third_party/OpenJarvis" "$BUILD/third_party/OpenJarvis"
cp -a "$SRC/sat_bench.py" "$BUILD/sat_bench.py"
if [ -d "$SRC/scripts" ]; then cp -a "$SRC/scripts" "$BUILD/scripts"; fi

# iso/: source only (skip prebuilt chroot/cache/binary/artifacts)
cp -a "$SRC/iso/auto" "$BUILD/iso/auto"
cp -a "$SRC/iso/config" "$BUILD/iso/config"
cp -a "$SRC/iso/build.sh" "$BUILD/iso/build.sh"
cp -a "$SRC/iso/VERSION" "$BUILD/iso/VERSION"
if [ -f "$SRC/iso/.gitignore" ]; then cp -a "$SRC/iso/.gitignore" "$BUILD/iso/.gitignore"; fi
chmod +x "$BUILD/iso/build.sh"

# drop python caches
find "$BUILD" -name __pycache__ -type d -prune -exec rm -rf {} + 2>/dev/null || true

echo "staged at $BUILD"
du -sh "$BUILD" 2>/dev/null || true
free -m | sed -n '2p'
