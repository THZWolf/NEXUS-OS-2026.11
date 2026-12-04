#!/bin/sh
find /tmp/lbtest -type f -exec grep -l "backports" {} + 2>/dev/null
echo FIND_DONE
