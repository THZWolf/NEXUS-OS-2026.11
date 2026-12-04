#!/bin/sh
grep -n -i -B 5 -A 20 "backports" /tmp/lbtest/config/bootstrap | head -120
echo SCRIPT_DONE
