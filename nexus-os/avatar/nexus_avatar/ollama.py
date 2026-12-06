"""Ponte HTTP mínima para o Ollama local."""

from __future__ import annotations

import json
import sys
import threading
import time
import urllib.request

from . import config, personality

_warm_lock = threading.Lock()
_warm_started = False
_model_lock = threading.Lock()


class ModelBusyError(RuntimeError):
    """Outra conversa já está usando o modelo local."""


def ask_ollama(messages: list[dict]) -> tuple[str, int]:
    if not _model_lock.acquire(timeout=config.MODEL_BUSY_TIMEOUT):
        raise ModelBusyError(
            "O modelo local está ocupado com outra resposta. Aguarde alguns segundos."
        )
    try:
        return _ask_ollama_locked(messages)
    finally:
        _model_lock.release()


def _ask_ollama_locked(messages: list[dict]) -> tuple[str, int]:
    payload = {
        "model": config.MODEL,
        "stream": False,
        "keep_alive": config.KEEP_ALIVE,
        "options": {
            "temperature": 0.35,
            "top_p": 0.9,
            "repeat_penalty": 1.08,
            "num_predict": 160,
            "num_ctx": 1024,
        },
        "messages": [
            {"role": "system", "content": personality.system_prompt()},
            *messages,
        ],
    }
    request = urllib.request.Request(
        f"{config.OLLAMA_URL}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    started = time.monotonic()
    with urllib.request.urlopen(request, timeout=config.REQUEST_TIMEOUT) as response:
        data = json.loads(response.read().decode("utf-8"))
    elapsed_ms = int((time.monotonic() - started) * 1000)
    message = data.get("message") or {}
    reply = message.get("content") if isinstance(message, dict) else ""
    reply = reply.strip() if isinstance(reply, str) else ""
    if not reply:
        raise ValueError("O modelo local retornou uma resposta vazia.")
    return reply, elapsed_ms


def warm_model() -> None:
    """Carrega o modelo em segundo plano; falhas são apenas registradas."""
    global _warm_started
    with _warm_lock:
        if _warm_started:
            return
        _warm_started = True
    payload = {
        "model": config.MODEL,
        "prompt": "ok",
        "stream": False,
        "keep_alive": config.KEEP_ALIVE,
        "options": {"num_predict": 1, "num_ctx": 1024},
    }
    try:
        request = urllib.request.Request(
            f"{config.OLLAMA_URL}/api/generate",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=config.REQUEST_TIMEOUT):
            pass
        print("avatar: modelo pré-aquecido", file=sys.stderr)
    except Exception as exc:  # noqa: BLE001 - pré-aquecimento é best-effort
        print(f"avatar: pré-aquecimento falhou: {exc}", file=sys.stderr)
    finally:
        with _warm_lock:
            _warm_started = False
