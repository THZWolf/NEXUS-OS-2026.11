"""Utilitários pequenos compartilhados pelos módulos do avatar."""

from __future__ import annotations

from datetime import datetime


def now_iso() -> str:
    """Data/hora local em ISO 8601, com fuso e precisão de segundos."""
    return datetime.now().astimezone().isoformat(timespec="seconds")
