#!/usr/bin/env python3
import sys
sys.path.insert(0, "/mnt/d/submission.zip/NEXUS/nexu-builder/tests")
from pathlib import Path

BOOTSTRAP = Path("/mnt/d/submission.zip/NEXUS/nexus-os/bootstrap")
content = (BOOTSTRAP / "MANIFEST.md").read_text(encoding="utf-8").lower()
print("depend in content:", "depend" in content)
print("independente in content:", "independente" in content)
idx = content.find("depend")
print("context:", repr(content[idx:idx+30]) if idx >= 0 else "NOT FOUND")
print("Full assert:", "depend" in content or "independente" in content)
