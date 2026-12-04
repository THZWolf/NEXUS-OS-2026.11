#!/bin/sh
dpkg -L librsvg2-bin 2>/dev/null | grep bin
echo LS_DONE
which rsvg-convert
echo WHICH_DONE
