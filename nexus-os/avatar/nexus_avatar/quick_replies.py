"""Respostas locais e verificáveis para intenções comuns (sem modelo)."""

from __future__ import annotations

import re
import unicodedata

from . import status

_IDENTITY_KEYS = (
    "quemevoce",
    "quemeevoce",
    "quemevc",
    "quemsoueu",
    "seunome",
    "qualoseunome",
    "oquevocee",
    "voceeumnpc",
    "voceeumrobo",
)
_GREETINGS = ("oi", "ola", "bomdia", "boatarde", "boanoite", "eai", "opa")
_GREETING_PREFIXES = ("oi", "ola", "bomdia", "boatarde", "boanoite", "opa")


def _normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text.lower())
    return "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")


def quick_reply(text: str) -> str | None:
    """Devolve uma resposta instantânea ou None quando o modelo deve responder."""
    normalized = _normalize(text)
    compact = re.sub(r"[^a-z0-9]", "", normalized)
    words = set(re.findall(r"[a-z0-9]+", normalized))

    if any(key in compact for key in _IDENTITY_KEYS):
        return (
            "Sou o Nexus, o avatar 3D do NEXUS OS 2026.11. Funciono 100% offline neste "
            "computador: o texto é gerado pelo modelo qwen2.5:0.5b via Ollama, sem nuvem e "
            "sem telemetria. Posso conversar, informar o estado do sistema, dar dicas de "
            "segurança e abrir o God's Eye View 3D."
        )

    if (
        "status" in words
        or "ram" in words
        or "memoria" in compact
        or "uptime" in words
        or "comoestaosistema" in compact
        or "estadosistema" in compact
        or "quantadememoria" in compact
    ):
        current = status.system_status()
        loaded = "carregado" if current["loaded_model"] else "ocioso"
        globe = "online" if current["globe"] else "offline"
        minutes = current["uptime_s"] // 60
        return (
            f"Estado atual: {current['ram_used_mb']} MB de {current['ram_total_mb']} MB de RAM "
            f"em uso, uptime de {minutes} minutos, Ollama {'online' if current['ollama'] else 'offline'}, "
            f"modelo {loaded} e God's Eye {globe}. Tudo roda localmente neste computador."
        )

    if "globo" in words or "godseye" in compact or ("god" in words and "eye" in words):
        return (
            "O God's Eye View é o globo 3D local do NEXUS OS, em http://127.0.0.1:3001. "
            "Ele usa Cesium para renderizar a Terra e roda no seu computador, sem enviar "
            "dados para fora. Abra pelo ícone 'God's Eye View 3D' na área de trabalho — "
            "use um app 3D por vez para manter a fluidez."
        )

    if "seguranca" in words:
        return (
            "Use senhas longas e únicas, mantenha o sistema atualizado, ative o bloqueio de "
            "tela e evite abrir anexos ou executáveis de origem desconhecida. Para analisar "
            "tráfego, o Suricata está instalado e pode ser iniciado sob demanda."
        )

    if compact in _GREETINGS or (
        len(compact) <= 30 and compact.startswith(_GREETING_PREFIXES)
    ):
        return (
            "Olá! Eu sou o Nexus. Posso conversar com você, mostrar o estado do sistema ou "
            "orientar a abrir o God's Eye 3D. Como posso ajudar?"
        )

    if "obrigado" in compact or "obrigada" in compact or "valeu" in compact:
        return "De nada! Estou aqui se precisar."

    if (
        "ajuda" in words
        or ("pode" in words and "fazer" in words)
        or ("posso" in words and "fazer" in words)
        or {"como", "funciona"} <= words
    ):
        return (
            "Posso conversar sobre o NEXUS OS, dar dicas de segurança, informar RAM e uptime "
            "e orientar a abrir o God's Eye View 3D. Também respondo perguntas gerais usando "
            "o modelo local qwen2.5:0.5b."
        )

    return None
