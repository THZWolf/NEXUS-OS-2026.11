"""Leitura do estado local da máquina e do Ollama."""

from __future__ import annotations

import json
import socket
import urllib.error
import urllib.request
from pathlib import Path

from . import config
from .util import now_iso


def _port_open(port: int, timeout: float = 0.25) -> bool:
    try:
        with socket.create_connection((config.HOST, port), timeout=timeout):
            return True
    except OSError:
        return False


def _read_meminfo() -> tuple[int, int]:
    total = available = 0
    try:
        for line in Path("/proc/meminfo").read_text(encoding="ascii").splitlines():
            if line.startswith("MemTotal:"):
                total = int(line.split()[1]) // 1024
            elif line.startswith("MemAvailable:"):
                available = int(line.split()[1]) // 1024
    except (OSError, ValueError, IndexError):
        pass
    return total, available


def _uptime_seconds() -> int:
    try:
        return int(float(Path("/proc/uptime").read_text(encoding="ascii").split()[0]))
    except (OSError, ValueError, IndexError):
        return 0


def _ollama_ps() -> dict | None:
    try:
        request = urllib.request.Request(f"{config.OLLAMA_URL}/api/ps", method="GET")
        with urllib.request.urlopen(request, timeout=1.2) as response:
            data = json.loads(response.read().decode("utf-8"))
        models = data.get("models") or []
        if models:
            first = models[0]
            return {
                "name": first.get("name") or first.get("model"),
                "size_mb": round(int(first.get("size") or 0) / (1024 * 1024)),
            }
    except (OSError, ValueError, urllib.error.URLError):
        pass
    return None


def system_status() -> dict:
    total, available = _read_meminfo()
    loaded = _ollama_ps()
    return {
        "status": "ok",
        "time": now_iso(),
        "uptime_s": _uptime_seconds(),
        "ram_total_mb": total,
        "ram_available_mb": available,
        "ram_used_mb": max(total - available, 0),
        "ollama": _port_open(config.OLLAMA_PORT),
        "globe": _port_open(config.GODSEYE_PORT),
        "model": config.MODEL,
        "loaded_model": loaded["name"] if loaded else None,
        "loaded_size_mb": loaded["size_mb"] if loaded else 0,
    }
