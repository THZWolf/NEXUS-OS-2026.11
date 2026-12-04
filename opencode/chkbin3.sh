#!/bin/sh
dpkg -L librsvg2-bin > /tmp/lb_files.txt
cat /tmp/lb_files.txt
echo FILES_DONE
ls -la /usr/bin/ | grep -i rsvg
echo LS_RSVG_DONE
find /usr -name "*rsvg*" -maxdepth 3 2>/dev/null
echo FIND_DONE
