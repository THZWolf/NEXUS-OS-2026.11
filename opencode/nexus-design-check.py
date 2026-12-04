#!/usr/bin/env python3
from pathlib import Path
p = Path("/mnt/c/Users/Salles/AppData/Local/Temp/opencode/nexus-futuristic-design/index.html")
data = p.read_bytes()
try:
    text = data.decode("utf-8")
    print("UTF8_OK")
    for probe in ["Início", "Configurações", "Segurança", "Nexus OS", "pt-BR", "ção"]:
        print(repr(probe), text.count(probe))
    print("LEN", len(text))
except Exception as e:
    print("UTF8_FAIL", e)
raw = data[:64]
print("BYTES", raw)
print("BOM", data.startswith(b"\xef\xbb\xbf"))
print("HAS_CR", b"\r" in data)
print("HAS_FFFD", b"\xef\xbf\xbd" in data)
