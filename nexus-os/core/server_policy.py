"""WebSocket origin policy for the loopback event service."""

from __future__ import annotations

#: Origins allowed to open the live-event WebSocket (None = no Origin header).
ALLOWED_ORIGINS = frozenset({None, "http://127.0.0.1:8765"})


def origin_allowed(origin: str | None) -> bool:
    """Return True when *origin* may open the live-event WebSocket."""
    return origin in ALLOWED_ORIGINS
