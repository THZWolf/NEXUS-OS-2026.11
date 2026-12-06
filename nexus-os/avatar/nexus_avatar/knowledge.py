"""Fatos verificáveis do NEXUS OS usados pelo avatar e pelo diagnóstico.

Este módulo concentra o conhecimento do projeto em texto curto. Ele é usado
para responder perguntas frequentes sem acionar o modelo local e para montar
o contexto do prompt de sistema.
"""

from __future__ import annotations

PROJECT_NAME = "NEXUS OS 2026.11"
PROJECT_VERSION = "2026.11"
PROJECT_REPO = "https://github.com/THZWolf/NEXUS-OS-2026.11"
PROJECT_BASE = "Debian 12 (bookworm), XFCE e Firefox ESR"
PROJECT_FOCUS = "privacidade, operação offline e diagnóstico defensivo"

APPS = (
    ("Avatar NEXUS", "http://127.0.0.1:8766", "avatar 3D com chat e IA local"),
    ("God's Eye View", "http://127.0.0.1:3001", "globo 3D Cesium"),
    (
        "Dashboard NEXUS",
        "http://127.0.0.1:8766/dashboard",
        "painel com estado ao vivo",
    ),
    ("NEXUS Doctor", "nexus-doctor", "diagnóstico de serviços, portas, RAM e disco"),
)


def project_overview() -> str:
    return (
        f"O {PROJECT_NAME} é um sistema operacional local baseado em {PROJECT_BASE}, "
        f"com foco em {PROJECT_FOCUS}. Ele reúne o dashboard convergente, o Avatar 3D "
        "com IA offline (Ollama + qwen2.5:0.5b), o globo God's Eye View (Cesium) e "
        "ferramentas de segurança e recuperação. O código e a documentação ficam em "
        f"{PROJECT_REPO}."
    )


def version_overview() -> str:
    return (
        f"A versão atual é {PROJECT_VERSION}. Ela é baseada em {PROJECT_BASE} e "
        "inclui o módulo 3D local, o dashboard, os serviços systemd e o diagnóstico "
        "assistido. A versão e os detalhes de build ficam no repositório oficial: "
        f"{PROJECT_REPO}."
    )


def install_overview() -> str:
    return (
        "Para instalar ou reaplicar o módulo 3D, clone o repositório, entre na pasta e "
        "rode `sudo bash nexus-os/install-avatar-godseye.sh`. O instalador copia o "
        "avatar para /opt/nexus-os/avatar, o globo para /var/lib/nexus-os/godseye, "
        "instala os serviços systemd e cria os atalhos. Requisitos: Debian 12 ou 13, "
        "Python 3.9+, Ollama com qwen2.5:0.5b e o build do God's Eye em "
        "/home/Salles/gods-eye-view/dist."
    )


def apps_overview() -> str:
    lines = [
        f"{name} — {description} ({address})" for name, address, description in APPS
    ]
    return (
        "Aplicativos locais do NEXUS: "
        + "; ".join(lines)
        + ". Todos escutam apenas em 127.0.0.1 e não enviam dados para fora."
    )


def model_overview(loaded_model: str | None = None) -> str:
    state = f"agora carregado: {loaded_model}" if loaded_model else "ocioso no momento"
    return (
        "O modelo local é o qwen2.5:0.5b, com cerca de 379 MB, executado pelo Ollama "
        f"em 127.0.0.1:11434 ({state}). Ele roda na CPU, com contexto de 1024 tokens; "
        "a primeira resposta pode levar de 20 a 60 segundos e as seguintes ficam em "
        "torno de 8 segundos. Nada é enviado para a nuvem."
    )


def privacy_overview() -> str:
    return (
        "O NEXUS foi desenhado para funcionar offline: avatar, chat, globo e "
        "diagnóstico escutam apenas em 127.0.0.1 e não têm telemetria. O histórico do "
        "avatar fica em /var/lib/nexus-os/avatar/events.jsonl. O God's Eye pode buscar "
        "tiles externos quando você permite, mas a interface e o globo base funcionam "
        "localmente."
    )


def security_overview() -> str:
    return (
        "Use senhas longas e únicas, mantenha o sistema atualizado, ative o bloqueio de "
        "tela e evite abrir anexos ou executáveis de origem desconhecida. Para analisar "
        "tráfego, o Suricata está instalado e pode ser iniciado sob demanda; nenhum "
        "sensor é ativado automaticamente. Rode `nexus-doctor` para verificar serviços, "
        "portas, RAM e disco."
    )


def capabilities_overview() -> str:
    return (
        "Posso conversar sobre o NEXUS OS, explicar a arquitetura e os aplicativos, "
        "informar RAM, disco, CPU, uptime, data e hora, dar dicas de segurança e "
        "privacidade, executar um diagnóstico local e orientar a abrir o God's Eye View "
        "3D ou o dashboard. Também respondo perguntas gerais usando o modelo local "
        "qwen2.5:0.5b."
    )


def credits_overview() -> str:
    return (
        "O NEXUS OS 2026.11 é mantido no repositório "
        f"{PROJECT_REPO}. O avatar usa Three.js (MIT), o globo usa CesiumJS e o chat "
        "local usa Ollama com qwen2.5:0.5b; cada componente mantém sua própria licença. "
        "O código do NEXUS está disponível nesse repositório."
    )


def project_context() -> str:
    """Resumo compacto para o prompt de sistema (sem dados voláteis)."""
    return (
        f"{PROJECT_NAME}: base {PROJECT_BASE}; foco em {PROJECT_FOCUS}. "
        "Apps: Avatar 3D em 127.0.0.1:8766, God's Eye em 127.0.0.1:3001, "
        "dashboard em 127.0.0.1:8766/dashboard e o comando nexus-doctor. "
        "Modelo local: qwen2.5:0.5b via Ollama, offline. "
        f"Repositório: {PROJECT_REPO}."
    )
