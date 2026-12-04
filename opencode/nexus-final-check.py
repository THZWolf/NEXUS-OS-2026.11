#!/usr/bin/env python3
from pathlib import Path

p = Path("/mnt/d/submission.zip/NEXUS/nexus-os/index.html")
t = p.read_text(encoding="utf-8")
for probe in ["bootIntro", "bootEmblem", "bootWord", "NEXUS", "lang=\"pt-BR\"", "prefers-reduced-motion"]:
    print(probe, "->", t.count(probe))
print("LEN", len(t))
