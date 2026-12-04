#!/bin/sh
ls -la /usr/bin/rvg /usr/bin/rvg-convert
test -e /usr/bin/rvg && echo RVG_EXISTS || echo RVG_MISSING
rsvg --version 2>&1 | head -2
echo CHK_DONE
