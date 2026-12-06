"""Respostas locais e verificáveis para intenções comuns (sem modelo)."""

from __future__ import annotations

import re
import unicodedata
from datetime import datetime

from . import diagnostics, knowledge, status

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


def _compact(normalized: str) -> str:
    return re.sub(r"[^a-z0-9]", "", normalized)


def _has(words: set[str], compact: str, *terms: str) -> bool:
    return any(term in words or term in compact for term in terms)


def _local_time(current: dict) -> str:
    try:
        moment = datetime.fromisoformat(str(current.get("time") or ""))
    except (TypeError, ValueError):
        moment = datetime.now().astimezone()
    return moment.strftime("%d/%m/%Y às %H:%M")


def quick_reply(text: str) -> str | None:
    """Devolve uma resposta instantânea ou None quando o modelo deve responder."""
    normalized = _normalize(text)
    compact = _compact(normalized)
    words = set(re.findall(r"[a-z0-9]+", normalized))

    if any(key in compact for key in _IDENTITY_KEYS):
        return (
            "Sou o Nexus, o avatar 3D do NEXUS OS 2026.11. Funciono 100% offline neste "
            "computador: o texto é gerado pelo modelo qwen2.5:0.5b via Ollama, sem nuvem e "
            "sem telemetria. Posso conversar, informar o estado do sistema, executar um "
            "diagnóstico local e orientar a abrir o God's Eye View 3D."
        )

    if "obrigado" in compact or "obrigada" in compact or "valeu" in compact:
        return "De nada! Estou aqui se precisar."

    if _has(words, compact, "tchau", "adeus", "ate logo", "ate mais", "falou"):
        return "Até logo! Se precisar, o Avatar NEXUS continua aqui, offline."

    if compact in _GREETINGS or (
        len(compact) <= 30 and compact.startswith(_GREETING_PREFIXES)
    ):
        return (
            "Olá! Eu sou o Nexus. Posso conversar com você, mostrar o estado do sistema, "
            "executar um diagnóstico ou orientar a abrir o God's Eye 3D. Como posso ajudar?"
        )

    if _has(words, compact, "quemcriou", "quemfez", "autor", "autoria", "criador", "licenca", "creditos"):
        return knowledge.credits_overview()

    if "nexus" in words and (
        words & {"que", "sobre", "projeto", "sistema", "visao", "resumo", "explica", "explicar", "significa", "os"}
    ) or compact in {"nexus", "nexusos", "nexusos2026", "nexusos202611"}:
        return knowledge.project_overview()

    if _has(words, compact, "versao", "version", "build", "2026"):
        return knowledge.version_overview()

    if _has(
        words,
        compact,
        "instalar",
        "instalacao",
        "instale",
        "iso",
        "virtualbox",
        "vm",
        "clonar",
        "repositorio",
        "github",
    ):
        return knowledge.install_overview()

    if _has(
        words,
        compact,
        "aplicativos",
        "apps",
        "programas",
        "ferramentas",
        "dashboard",
        "openjarvis",
        "saturn",
        "atalhos",
    ):
        return knowledge.apps_overview()

    if _has(
        words,
        compact,
        "modelo",
        "qwen",
        "ollama",
        "ialocal",
        "inteligenciaartificial",
    ):
        current = status.system_status()
        return knowledge.model_overview(current.get("loaded_model"))

    if "globo" in words or "godseye" in compact or ("god" in words and "eye" in words):
        return (
            "O God's Eye View é o globo 3D local do NEXUS OS, em http://127.0.0.1:3001. "
            "Ele usa Cesium para renderizar a Terra e roda no seu computador, sem enviar "
            "dados para fora. Abra pelo ícone 'God's Eye View 3D' na área de trabalho — "
            "use um app 3D por vez para manter a fluidez."
        )

    if _has(words, compact, "privacidade", "nuvem", "telemetria", "internet", "offline"):
        return knowledge.privacy_overview()

    if _has(words, compact, "seguranca", "seguro", "senha", "senhas", "protecao", "suricata"):
        return knowledge.security_overview()

    if _has(
        words,
        compact,
        "diagnostico",
        "diagnosticar",
        "erro",
        "problema",
        "falha",
        "travando",
        "travou",
        "lento",
        "lenta",
        "quebrado",
        "corrigir",
        "bug",
        "naofunciona",
        "naoabre",
        "naocarrega",
        "naoresponde",
    ):
        try:
            report = diagnostics.collect()
            return diagnostics.summary_text(report)
        except Exception:  # noqa: BLE001 - diagnóstico é best-effort
            return (
                "Não consegui executar o diagnóstico local agora. Tente no terminal: "
                "`nexus-doctor`. Se o Avatar estiver lento, feche abas antigas e use um "
                "app 3D por vez."
            )

    if _has(words, compact, "horas", "hora", "quehoras", "data", "dia", "hoje", "agora", "momento"):
        current = status.system_status()
        return f"Agora são {_local_time(current)} (horário local deste computador)."

    if _has(words, compact, "disco", "armazenamento", "espaco", "hd", "ssd"):
        current = status.system_status()
        return (
            f"Armazenamento: {current.get('disk_used_gb', 0)} GB usados de "
            f"{current.get('disk_total_gb', 0)} GB "
            f"({current.get('disk_percent', 0)}% em uso), com "
            f"{current.get('disk_free_gb', 0)} GB livres. O histórico do avatar e o "
            "build do globo ficam em /var/lib/nexus-os."
        )

    if _has(words, compact, "cpu", "processador", "carga", "load", "desempenho"):
        current = status.system_status()
        return (
            f"CPU: {current.get('cpu_count', 0)} núcleos, carga média de "
            f"{float(current.get('load_1') or 0):.2f} no último minuto. "
            f"RAM: {current.get('ram_used_mb', 0)} de {current.get('ram_total_mb', 0)} MB. "
            "Em 2 GB, use um app 3D por vez para evitar swap."
        )

    if (
        "status" in words
        or "ram" in words
        or "memoria" in compact
        or "uptime" in words
        or "comoestaosistema" in compact
        or "estadosistema" in compact
        or "quantadememoria" in compact
        or "saude" in words
    ):
        current = status.system_status()
        loaded = "carregado" if current.get("loaded_model") else "ocioso"
        globe = "online" if current.get("globe") else "offline"
        minutes = int(current.get("uptime_s") or 0) // 60
        return (
            f"Estado atual: {current.get('ram_used_mb', 0)} MB de "
            f"{current.get('ram_total_mb', 0)} MB de RAM em uso, uptime de {minutes} "
            f"minutos, Ollama {'online' if current.get('ollama') else 'offline'}, "
            f"modelo {loaded} e God's Eye {globe}. Tudo roda localmente neste computador."
        )

    if (
        "ajuda" in words
        or ("pode" in words and "fazer" in words)
        or ("posso" in words and "fazer" in words)
        or {"como", "funciona"} <= words
    ):
        return knowledge.capabilities_overview()

    return None
