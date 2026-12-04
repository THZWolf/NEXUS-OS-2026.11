#!/usr/bin/env python3
from pathlib import Path

p = Path("/usr/lib/live/build/lb_binary_syslinux")
s = p.read_text()
marker = 'tmpdir="$(mktemp -d)"\n'
guard = '\tif [ ! -e "${_TARGET}/bootlogo" ]; then\n\t    (cd "${_TARGET}" && : | cpio -o -H newc > bootlogo)\n\tfi\n'
if "NEXUS_BOOTLOGO_GUARD" in s:
    print("ALREADY_PATCHED")
else:
    if marker not in s:
        print("MARKER_NOT_FOUND")
        raise SystemExit(2)
    s = s.replace(marker, guard + marker, 1)
    p.write_text(s)
    print("PATCHED")
