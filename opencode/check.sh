#!/bin/sh
for p in suricata libhtp2 yara clamav; do
  printf '%s: ' "$p"
  grep -c "^Package: $p$" /tmp/Packages
done
echo ALLDONE
