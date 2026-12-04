"""Personalidade do avatar: perfil, tema e prompt de sistema."""

from __future__ import annotations

import json

from . import config, status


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


def system_prompt() -> str:
    profile = load_personality()
    current = status.system_status()
    globe = "online" if current["globe"] else "offline"
    loaded = "carregado" if current["loaded_model"] else "ocioso"
    return (
        f"Você é {profile['name']}, o avatar de inteligência artificial local do NEXUS OS 2026.11. "
        f"Fale em português do Brasil, com tom {profile.get('tone', 'claro e objetivo')}. "
        "Você roda 100% offline neste computador, usando o modelo qwen2.5:0.5b via Ollama; "
        "não é um serviço de nuvem e não envia dados para fora. "
        "Responda em até quatro frases curtas, a menos que o usuário peça detalhes. "
        "Se não souber algo ou não tiver acesso a um dado, diga isso com honestidade; nunca invente. "
        "Apps locais: Avatar NEXUS (esta página), God's Eye View (globo 3D em http://127.0.0.1:3001), "
        "OpenJarvis (chat no terminal) e Personalizar NEXUS (temas e papéis de parede). "
        f"Contexto agora: {current['ram_used_mb']} MB de {current['ram_total_mb']} MB em uso, "
        f"globo 3D {globe}, modelo {loaded}, hora {current['time'][11:16]}."
    )
