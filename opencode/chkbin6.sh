#!/bin/sh
echo "=== dpkg state ==="
dpkg -l librsvg2-bin librsvg2-2 librsvg2-common 2>&1 | tail -8
echo "=== ls bin ==="
ls -la /usr/bin/ | grep -i rsvg || echo NO_RSVG_IN_BIN
echo "=== find ==="
find / -maxdepth 4 -name "rsvg*" -type f 2>/dev/null | head -20
echo "=== dpkg file list (rsvg entries) ==="
dpkg -L librsvg2-bin 2>&1 | grep -i rsvg
echo "=== DONE ==="
