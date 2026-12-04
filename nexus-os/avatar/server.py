#!/usr/bin/env python3
"""Ponto de entrada do Avatar NEXUS.

A implementação vive no pacote ``nexus_avatar`` (ao lado deste arquivo), o que
mantém o servidor testável e o ponto de entrada compatível com o systemd.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Garante que o pacote seja encontrado mesmo quando o script é chamado por
# caminho absoluto ou por um symlink.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from nexus_avatar.web import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
