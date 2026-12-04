#!/usr/bin/env python3
from pathlib import Path

p = Path("/mnt/d/submission.zip/NEXUS/nexu-builder/tests/test_build_setup_ps1.py")
s = p.read_text(encoding="utf-8")
i = s.find('HARNESS = r"""')
j = s.find('"""', i + 14)
print(s[i:j + 3])
