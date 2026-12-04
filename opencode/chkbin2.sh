#!/bin/sh
dpkg -l librsvg2-bin 2>&1 | tail -5
echo LS_DONE
apt-get install -y --reinstall librsvg2-bin
echo REINSTALL_DONE
ls -la /usr/bin/rvg-convert
echo LS2_DONE
