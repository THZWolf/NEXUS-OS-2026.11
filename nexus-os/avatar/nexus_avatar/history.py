"""Persistência local do histórico de conversas em JSON Lines."""

from __future__ import annotations

import json
import sys
from collections import deque
from pathlib import Path

from . import config
from .util import now_iso


def events_file() -> Path:
    return config.DATA_DIR / "events.jsonl"


def _rotate_events(path: Path) -> None:
    try:
        if path.exists() and path.stat().st_size > config.EVENTS_MAX_BYTES:
            backup = path.with_suffix(".jsonl.1")
            if backup.exists():
                backup.unlink()
            path.rename(backup)
    except OSError:
        pass


def record_event(user: str, assistant: str, elapsed_ms: int) -> None:
    path = events_file()
    try:
        config.DATA_DIR.mkdir(parents=True, exist_ok=True)
        _rotate_events(path)
        record = {
            "ts": now_iso(),
            "user": user,
            "assistant": assistant,
            "elapsed_ms": elapsed_ms,
            "model": config.MODEL,
        }
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    except OSError as exc:
        print(f"avatar: could not record event: {exc}", file=sys.stderr)


def read_history(limit: int = 6) -> list[dict]:
    path = events_file()
    if not path.exists():
        return []
    try:
        with path.open("r", encoding="utf-8", errors="replace") as handle:
            lines = deque(handle, maxlen=limit)
    except OSError:
        return []
    messages: list[dict] = []
    for line in lines:
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        user = record.get("user")
        assistant = record.get("assistant")
        if isinstance(user, str) and user:
            messages.append(
                {"role": "user", "content": user[: config.MAX_MESSAGE_CHARS]}
            )
        if isinstance(assistant, str) and assistant:
            messages.append(
                {"role": "assistant", "content": assistant[: config.MAX_MESSAGE_CHARS]}
            )
    return messages
