#!/bin/sh
apt-get install -y --reinstall librsvg2-bin > /tmp/reinst.log 2>&1
echo REINST_RC=$?
ls -la /usr/bin/rvg /usr/bin/rvg-convert
echo LS_DONE
rsvg --version > /tmp/rsvgv.txt 2>&1
cat /tmp/rsvgv.txt
echo VER_DONE
