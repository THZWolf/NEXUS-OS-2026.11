#!/bin/sh
grep -n -i -E "backports|Err|Failed|Release|Reading|Building|not found|Unable|E: " /root/nexus-build/build.log | tail -80
echo GREP_DONE
