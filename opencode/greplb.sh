#!/bin/sh
grep -rn "rsvg" /usr/lib/live/build/ 2>/dev/null | head -20
echo GREP_DONE
