#!/usr/bin/env python3
from pathlib import Path

p = Path("/mnt/d/submission.zip/NEXUS/nexu-builder/tests/test_build_scripts_sh.py")
s = p.read_text(encoding="utf-8")
old = '"deb https://deb.debian.org/debian bookworm-backports main",'
new = '"deb http://deb.debian.org/debian bookworm-backports main",'
if old not in s:
    raise SystemExit("OLD_NOT_FOUND")
p.write_text(s.replace(old, new, 1), encoding="utf-8")
print("TEST_UPDATED")
