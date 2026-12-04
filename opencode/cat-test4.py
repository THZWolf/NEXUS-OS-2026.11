#!/usr/bin/env python3
from pathlib import Path

p = Path("/mnt/d/submission.zip/NEXUS/nexu-builder/tests/test_build_setup_ps1.py")
s = p.read_text(encoding="utf-8")
for key in ["REPO =", "HARNESS =", "COMMON =", "MAIN =", "FILES_PRESENT", "BACKUP ="]:
    i = 0
    while True:
        i = s.find(key, i)
        if i == -1:
            break
        print("=====", key, "=====")
        print(s[max(0, i - 120) : i + 220].replace("\n", "\n"))
        i += len(key)
