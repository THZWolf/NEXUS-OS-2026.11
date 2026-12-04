#!/bin/sh
dpkg -L live-build 2>/dev/null | grep -i -E "apt|chroot|source" | head -40
echo LIST_DONE
