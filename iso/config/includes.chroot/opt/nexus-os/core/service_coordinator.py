"""Start the local systemd services and poll their health endpoints.

The collaborators (``run``, ``opener``, ``sleep``, ``clock``) are injectable
so the boot sequence can be tested without systemd or a live server.
"""

from __future__ import annotations

import subprocess
import time
from collections.abc import Callable, Sequence
from typing import Any
from urllib.error import URLError
from urllib.request import urlopen

SERVICES = ("nexus-server.service", "nexus-avatar.service")
HEALTH_ENDPOINTS = ("http://127.0.0.1:8765/health", "http://127.0.0.1:8766/health")
UI_URL = "http://127.0.0.1:8766/"


def start_services(
    services: Sequence[str] = SERVICES,
    *,
    run: Callable[..., Any] = subprocess.run,
) -> tuple[int, str | None]:
    """Start *services* in order; return ``(0, None)`` or the failing exit code and message."""
    for service in services:
        result = run(
            ["systemctl", "start", service],
            check=False,
            capture_output=True,
            text=True,
        )
        if result.returncode:
            detail = result.stderr.strip() or result.stdout.strip()
            return result.returncode, f"Failed to start {service}: {detail}"
    return 0, None


def wait_for_endpoint(
    url: str,
    timeout: float = 15,
    *,
    opener: Callable[..., Any] = urlopen,
    sleep: Callable[[float], None] = time.sleep,
    clock: Callable[[], float] = time.monotonic,
) -> bool:
    """Poll *url* until it answers 200 or *timeout* seconds elapse."""
    deadline = clock() + timeout
    while clock() < deadline:
        try:
            with opener(url, timeout=1) as response:
                if response.status == 200:
                    return True
        except (OSError, URLError):
            sleep(0.25)
    return False
