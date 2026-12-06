"""Personalidade do avatar: perfil, tema e prompt de sistema."""

from __future__ import annotations

import json
from datetime import datetime

from . import config, knowledge, status
from .util import now_iso


def load_personality() -> dict:
    profile = dict(config.DEFAULT_PERSONALITY)
    try:
        raw = json.loads(config.PERSONALITY_FILE.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            for key in ("name", "language", "tone", "theme"):
                value = raw.get(key)
                if isinstance(value, str) and value.strip():
                    profile[key] = value.strip()
    except (OSError, json.JSONDecodeError):
        pass
    if profile.get("theme") not in config.THEME_COLORS:
        profile["theme"] = "cyan"
    return profile


def personality_payload() -> dict:
    profile = load_personality()
    accent, glow = config.THEME_COLORS[profile["theme"]]
    return {
        "name": profile["name"],
        "theme": profile["theme"],
        "accent": accent,
        "glow": glow,
        "model": config.MODEL,
        "language": "pt-BR",
    }


def _local_time(iso_time: str) -> str:
    try:
        moment = datetime.fromisoformat(iso_time)
    except (TypeError, ValueError):
        moment = datetime.now().astimezone()
    return moment.strftime("%d/%m/%Y às %H:%M")


def system_prompt() -> str:
    profile = load_personality()
    current = status.system_status()
    globe = "online" if current.get("globe") else "offline"
    loaded = "carregado" if current.get("loaded_model") else "ocioso"
    when = _local_time(current.get("time") or now_iso())
    ram = f"{current.get('ram_used_mb', 0)} de {current.get('ram_total_mb', 0)} MB"
    disk = (
        f"{current.get('disk_free_gb', 0)} GB livres de "
        f"{current.get('disk_total_gb', 0)} GB"
    )
    uptime_min = int(current.get("uptime_s") or 0) // 60
    return (
        f"Você é {profile['name']}, o avatar de inteligência artificial local do "
        f"{knowledge.PROJECT_NAME}. Fale em português do Brasil, com tom "
        f"{profile.get('tone', 'claro e objetivo')}. "
        "Você roda 100% offline neste computador, usando o modelo "
        f"{config.MODEL} via Ollama; não é um serviço de nuvem e não envia dados "
        "para fora. Responda em até quatro frases curtas, a menos que o usuário "
        "peça detalhes. Se não souber algo ou não tiver acesso a um dado, diga "
        "isso com honestidade; nunca invente. "
        f"Fatos do projeto: {knowledge.project_context()} "
        f"Contexto agora: {when}, RAM {ram} em uso, disco com {disk}, uptime de "
        f"{uptime_min} minutos, Ollama {'online' if current.get('ollama') else 'offline'}, "
        f"modelo {loaded}, God's Eye {globe}. "
        "Quando a pergunta for sobre o NEXUS, priorize os fatos do projeto e o "
        "contexto acima em vez de supor."
    )
