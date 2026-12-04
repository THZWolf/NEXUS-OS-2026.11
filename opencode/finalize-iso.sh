#!/bin/sh
set -eu
cd /root/nexus-build/iso
version=$(cat VERSION)
release="NexusDesktopOS-Security-${version}-amd64.hybrid.iso"
if [ -f binary.hybrid.iso ]; then
    mv binary.hybrid.iso "$release"
fi
if [ ! -f "$release" ]; then
    echo "MISSING_ISO" >&2
    exit 1
fi
sha256sum "$release" > "$release.sha256"
build_info="NexusDesktopOS-Security-${version}-BUILD.txt"
{
    printf 'Version: %s\n' "$version"
    printf 'Build time (UTC): %s\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ')"
    printf 'Artifact: %s\n' "$release"
    printf 'Architecture: amd64\n'
    printf 'SHA-256: '
    sha256sum "$release" | cut -d ' ' -f 1
} > "$build_info"
echo "=== ISO ==="
ls -la "$release" "$release.sha256" "$build_info"
echo "=== file ==="
file "$release"
echo "=== squashfs ==="
unsquashfs -s binary/live/filesystem.squashfs | head -12
echo "=== sha256 ==="
cat "$release.sha256"
echo POST_DONE
