"""Configuração do Avatar NEXUS, derivada do ambiente.

Todos os valores podem ser ajustados por variável de ambiente para permitir
testes e instalações alternativas sem alterar o código.
"""

from __future__ import annotations

import os
from pathlib import Path

HOST = "127.0.0.1"
PORT = int(os.environ.get("NEXUS_AVATAR_PORT", "8766"))
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = Path(os.environ.get("NEXUS_AVATAR_DATA", "/var/lib/nexus-os/avatar"))
PERSONALITY_FILE = Path(
    os.environ.get("NEXUS_PERSONALITY_FILE", "/etc/nexus-os/personality.json")
)

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
OLLAMA_PORT = int(os.environ.get("OLLAMA_PORT", "11434"))
MODEL = os.environ.get("NEXUS_AVATAR_MODEL", "qwen2.5:0.5b")
GODSEYE_PORT = int(os.environ.get("NEXUS_GODSEYE_PORT", "3001"))
DASHBOARD_FILE = Path(
    os.environ.get("NEXUS_DASHBOARD_FILE", "/opt/nexus-os/index.html")
)
WARM_ON_START = os.environ.get("NEXUS_AVATAR_WARM", "1").strip().lower() not in (
    "0",
    "false",
    "no",
    "off",
)

MAX_BODY = 64 * 1024
MAX_MESSAGE_CHARS = 500
MAX_HISTORY_MESSAGES = 4
REQUEST_TIMEOUT = 90
MODEL_BUSY_TIMEOUT = 8
KEEP_ALIVE = "20m"
EVENTS_MAX_BYTES = 1_000_000

DEFAULT_PERSONALITY = {
    "name": "Nexus",
    "language": "pt-BR",
    "tone": "claro, respeitoso e objetivo",
    "theme": "cyan",
}
THEME_COLORS = {
    "cyan": ("#72e0c1", "#86b9ff"),
    "violet": ("#c7a6ff", "#72e0c1"),
    "amber": ("#ffd166", "#ff9f6b"),
}

STATIC_FILES = {
    "index.html": "text/html; charset=utf-8",
    "app.js": "text/javascript; charset=utf-8",
    "styles.css": "text/css; charset=utf-8",
    "three.module.js": "text/javascript; charset=utf-8",
    "nexus-avatar.svg": "image/svg+xml",
}
# Módulos ES adicionais servidos de /js/. Apenas .js é aceito nesse diretório.
STATIC_SCRIPT_DIR = "js"
STATIC_SCRIPT_TYPE = "text/javascript; charset=utf-8"
