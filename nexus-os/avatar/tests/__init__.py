"""Testes do Avatar NEXUS (biblioteca padrão, sem rede externa)."""

from __future__ import annotations

import sys
from pathlib import Path

AVATAR_DIR = Path(__file__).resolve().parents[1]
if str(AVATAR_DIR) not in sys.path:
    sys.path.insert(0, str(AVATAR_DIR))
