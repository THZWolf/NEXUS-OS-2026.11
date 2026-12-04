#!/bin/sh
sed -n '30,70p' /tmp/lbtest/config/chroot
echo ============
sed -n '40,120p' /tmp/lbtest/config/bootstrap
echo ============
echo SCRIPT_DONE
