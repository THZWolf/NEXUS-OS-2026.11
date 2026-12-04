#!/usr/bin/env python3
import os, subprocess, tempfile, unittest
from pathlib import Path

REPO = Path("/mnt/d/submission.zip/NEXUS")
HARNESS = (REPO / "nexu-builder" / "tests" / "harness.ps1")
print("HARNESS:", HARNESS, HARNESS.exists())
print("POWERSHELL env:", os.environ.get("POWERSHELL"))
COMMON = REPO / "nexu-builder" / "BuildSetup.Common.ps1"
MAIN = REPO / "nexu-builder" / "Build-Setup.ps1"
FILES_PRESENT = True
BACKUP = None

# replicate minimal run_harness from the test module
src = (REPO / "nexu-builder" / "tests" / "test_build_setup_ps1.py").read_text(encoding="utf-8")
i = src.find("HARNESS = ")
print(src[i-200:i+400])
