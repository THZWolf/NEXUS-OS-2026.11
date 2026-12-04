#!/usr/bin/env python3
import subprocess, shutil, os, tempfile, unittest
from pathlib import Path

REPO = Path("/mnt/d/submission.zip/NEXUS")
src = (REPO / "nexu-builder" / "tests" / "test_build_setup_ps1.py").read_text(encoding="utf-8")
i = src.find('HARNESS = r"""')
j = src.find('"""', i + 14)
harness = src[i + 14 : j]
root = str(REPO)
script = harness.replace("@@ROOT@@", root.replace("'", "''"))
with tempfile.TemporaryDirectory() as tmp:
    h = Path(tmp) / "harness.ps1"
    h.write_text(script, encoding="ascii", newline="\n")
    for binname in ["powershell", "pwsh", "pwsh-preview"]:
        p = shutil.which(binname)
        print("WHICH", binname, "->", p)
    r = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(h)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180,
    )
    print("RC", r.returncode)
    print("STDOUT", r.stdout[-3000:])
    print("STDERR", r.stderr[-3000:])
