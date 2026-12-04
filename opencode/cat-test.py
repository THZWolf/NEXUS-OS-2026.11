#!/usr/bin/env python3
from pathlib import Path

p = Path("/mnt/d/submission.zip/NEXUS/nexu-builder/tests/test_build_scripts_sh.py")
s = p.read_text(encoding="utf-8")
i = s.find("class LiveBuildAutoConfigTests")
j = s.find("\nclass ", i + 10)
print(s[i:j])
