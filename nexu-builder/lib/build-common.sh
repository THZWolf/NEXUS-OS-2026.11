#!/bin/sh
# Shared helpers for the Nexus OS build scripts (iso/*.sh, nexu-builder/*.sh).
# This file only defines functions: sourcing it must have no side effects.

# nexus_require_root MESSAGE
# Fail with MESSAGE unless the effective user is root.
nexus_require_root() {
    if [ "$(id -u)" -ne 0 ]; then
        echo "$1" >&2
        return 1
    fi
}

# nexus_require_amd64 MESSAGE
# Fail with MESSAGE unless dpkg reports the amd64 architecture.
nexus_require_amd64() {
    if [ "$(dpkg --print-architecture)" != amd64 ]; then
        echo "$1" >&2
        return 1
    fi
}

# nexus_require_commands CMD...
# Check that every command is resolvable. On failure the standard
# "Missing required command" line is printed and the offending name is left
# in $NEXUS_MISSING_COMMAND so callers can append their own hint.
nexus_require_commands() {
    for nexus_cmd in "$@"; do
        if ! command -v "$nexus_cmd" >/dev/null 2>&1; then
            echo "Missing required command: $nexus_cmd" >&2
            NEXUS_MISSING_COMMAND=$nexus_cmd
            return 1
        fi
    done
    NEXUS_MISSING_COMMAND=
}

# nexus_validate_version VERSION
# Succeeds only for a YYYY.MM release version.
nexus_validate_version() {
    case "$1" in
        [0-9][0-9][0-9][0-9].[0-9][0-9]) return 0 ;;
        *) return 1 ;;
    esac
}

# nexus_release_iso_name VERSION
# Print the release ISO file name for VERSION.
nexus_release_iso_name() {
    printf 'NexusDesktopOS-Security-%s-amd64.hybrid.iso\n' "$1"
}

# nexus_verify_squashfs_metadata METADATA
# Check `unsquashfs -s` output (passed as a single argument); succeed only
# when the root filesystem uses zstd compression with 1 MiB blocks.
nexus_verify_squashfs_metadata() {
    if ! printf '%s\n' "$1" | grep -qi 'Compression.*zstd'; then
        echo "RootFS does not use zstd compression." >&2
        return 1
    fi
    if ! printf '%s\n' "$1" | grep -Eq 'Block size[[:space:]]+1048576'; then
        echo "RootFS block size is not 1 MiB." >&2
        return 1
    fi
}
