#!/usr/bin/env python3
from pathlib import Path

p = Path("/mnt/d/submission.zip/NEXUS/nexu-builder/tests/test_build_setup_ps1.py")
s = p.read_text(encoding="utf-8")
i = s.find("class PowerShellHarnessTests")
j = s.find("\nclass ", i + 10)
print(s[i:j])
k = s.find("def test_harness_reports_no_failures")
print("-----")
print(s[k - 200 : k + 1500])
