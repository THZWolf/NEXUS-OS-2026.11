"""Diagnóstico local do NEXUS OS, sem dependências externas.

O mesmo coletor alimenta o endpoint ``/api/diagnostics`` do avatar, as respostas
locais de diagnóstico e o comando ``nexus-doctor``.
"""

from __future__ import annotations

import json
import os
import platform
import subprocess
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path

from . import config, status
from .util import now_iso


@dataclass(frozen=True)
class Check:
    """Resultado de uma verificação individual."""

    id: str
    label: str
    ok: bool
    detail: str
    hint: str = ""
    required: bool = True


def _service_state(name: str) -> bool | None:
    """Retorna True/False para units systemd; None quando não é Linux."""
    if platform.system() != "Linux":
        return None
    try:
        result = subprocess.run(
            ["systemctl", "is-active", "--quiet", name],
            capture_output=True,
            timeout=2,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return result.returncode == 0


def _port_open(port: int) -> bool:
    return status._port_open(port)


def _http_json(url: str, timeout: float = 1.5) -> dict:
    request = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(request, timeout=timeout) as response:
        data = json.loads(response.read().decode("utf-8"))
    return data if isinstance(data, dict) else {}


def _model_present() -> bool:
    try:
        data = _http_json(f"{config.OLLAMA_URL}/api/tags")
    except (OSError, ValueError, urllib.error.URLError):
        return False
    models = data.get("models")
    if not isinstance(models, list):
        return False
    for model in models:
        if not isinstance(model, dict):
            continue
        if config.MODEL in (model.get("name"), model.get("model")):
            return True
    return False


def _assets_present() -> bool:
    required = (
        config.BASE_DIR / "index.html",
        config.BASE_DIR / "three.module.js",
        config.BASE_DIR / "js" / "scene.js",
        config.BASE_DIR / "js" / "chat.js",
    )
    return all(path.is_file() for path in required)


def _dashboard_present() -> bool:
    return config.DASHBOARD_FILE.is_file()


def _data_dir_writable() -> bool:
    if not config.DATA_DIR.exists():
        # O serviço cria o diretório no primeiro uso.
        return True
    return os.access(config.DATA_DIR, os.W_OK)


def _service_check(
    unit: str, port: int, label: str, hint: str
) -> Check:
    port_open = _port_open(port)
    service = _service_state(unit)
    if service is False:
        return Check(
            unit,
            label,
            False,
            f"serviço {unit} inativo (porta {port} {'aberta' if port_open else 'fechada'})",
            hint,
        )
    if not port_open:
        return Check(
            unit,
            label,
            False,
            f"porta {port} fechada",
            hint,
        )
    origin = "systemd ativo" if service else "processo local"
    return Check(unit, label, True, f"online em 127.0.0.1:{port} ({origin})")


def collect() -> dict:
    """Executa todas as verificações e devolve um relatório serializável."""
    current = status.system_status()
    checks: list[Check] = []

    ram_available = int(current.get("ram_available_mb") or 0)
    ram_total = int(current.get("ram_total_mb") or 0)
    ram_used = int(current.get("ram_used_mb") or 0)
    checks.append(
        Check(
            "ram",
            "Memória RAM",
            ram_available >= 150,
            f"{ram_used} MB usados de {ram_total} MB; {ram_available} MB disponíveis",
            "Feche abas antigas ou um dos apps 3D para liberar memória.",
        )
    )

    disk_free = float(current.get("disk_free_gb") or 0)
    disk_total = float(current.get("disk_total_gb") or 0)
    disk_percent = int(current.get("disk_percent") or 0)
    checks.append(
        Check(
            "disk",
            "Armazenamento",
            disk_free >= 0.5,
            f"{disk_total} GB no total, {disk_free} GB livres ({disk_percent}% em uso)",
            "Libere espaço antes de instalar modelos ou atualizar o sistema.",
        )
    )

    ollama_ok = bool(current.get("ollama"))
    checks.append(
        Check(
            "ollama",
            "Ollama",
            ollama_ok,
            "online em 127.0.0.1:11434" if ollama_ok else "offline",
            "Inicie com: sudo systemctl start ollama",
        )
    )

    if ollama_ok:
        model_ok = _model_present()
        checks.append(
            Check(
                "model",
                "Modelo local",
                model_ok,
                f"{config.MODEL} {'disponível' if model_ok else 'ausente'}",
                f"Baixe com: ollama pull {config.MODEL}",
            )
        )
    else:
        checks.append(
            Check(
                "model",
                "Modelo local",
                False,
                f"{config.MODEL} não verificável com o Ollama offline",
                f"Depois de iniciar o Ollama: ollama pull {config.MODEL}",
            )
        )

    checks.append(
        _service_check(
            "nexus-avatar",
            config.PORT,
            "Avatar NEXUS",
            "Rode: sudo systemctl restart nexus-avatar",
        )
    )
    checks.append(
        _service_check(
            "open-eye",
            config.GODSEYE_PORT,
            "God's Eye View",
            "Rode: sudo systemctl restart open-eye",
        )
    )

    assets_ok = _assets_present()
    checks.append(
        Check(
            "assets",
            "Arquivos 3D",
            assets_ok,
            "HTML, Three.js e módulos JS presentes"
            if assets_ok
            else "arquivos do avatar ausentes",
            "Reaplique o instalador: sudo bash nexus-os/install-avatar-godseye.sh",
        )
    )

    dashboard_ok = _dashboard_present()
    checks.append(
        Check(
            "dashboard",
            "Dashboard",
            dashboard_ok,
            f"disponível em {config.DASHBOARD_FILE}"
            if dashboard_ok
            else "arquivo do dashboard não encontrado",
            "Rode o instalador para integrar o dashboard.",
            required=False,
        )
    )

    data_ok = _data_dir_writable()
    checks.append(
        Check(
            "data",
            "Histórico local",
            data_ok,
            "diretório de dados gravável"
            if data_ok
            else "diretório de dados sem permissão de escrita",
            f"Ajuste as permissões de {config.DATA_DIR}.",
            required=False,
        )
    )

    required_ok = all(check.ok for check in checks if check.required)
    warnings = [check for check in checks if not check.ok and not check.required]
    if not required_ok:
        report_status = "fail"
    elif warnings:
        report_status = "warn"
    else:
        report_status = "ok"

    report = {
        "status": report_status,
        "ts": now_iso(),
        "version": "2026.11",
        "checks": [asdict(check) for check in checks],
        "summary": "",
    }
    report["summary"] = summary_text(report)
    return report


def summary_text(report: dict) -> str:
    """Resumo curto e acionável para o chat."""
    checks = report.get("checks") or []
    failures = [
        check
        for check in checks
        if isinstance(check, dict) and not check.get("ok") and check.get("required", True)
    ]
    warnings = [
        check
        for check in checks
        if isinstance(check, dict) and not check.get("ok") and not check.get("required", True)
    ]
    if not failures:
        text = (
            "Diagnóstico NEXUS: tudo certo. RAM, disco, Ollama, modelo, Avatar e "
            "God's Eye estão operacionais."
        )
        if warnings:
            labels = ", ".join(str(check.get("label")) for check in warnings)
            text += f" Avisos: {labels}."
        return text

    parts = []
    for check in failures[:3]:
        label = check.get("label") or check.get("id") or "item"
        detail = check.get("detail") or "falhou"
        parts.append(f"{label}: {detail}")
    text = "Diagnóstico NEXUS encontrou atenção em " + "; ".join(parts) + "."
    hint = next(
        (
            check.get("hint")
            for check in failures
            if isinstance(check.get("hint"), str) and check.get("hint")
        ),
        "",
    )
    if hint:
        text += f" Dica: {hint}"
    text += " Rode `nexus-doctor` para o relatório completo."
    return text


def format_report(report: dict) -> str:
    """Relatório em texto para o terminal."""
    lines = [
        f"NEXUS DOCTOR — {report.get('ts', '')}",
        f"STATUS: {str(report.get('status', 'unknown')).upper()}",
        "",
    ]
    for check in report.get("checks") or []:
        if not isinstance(check, dict):
            continue
        if check.get("ok"):
            mark = "OK"
        elif check.get("required", True):
            mark = "FALHA"
        else:
            mark = "AVISO"
        lines.append(f"[{mark}] {check.get('label', check.get('id', '?'))}: {check.get('detail', '')}")
        if not check.get("ok") and check.get("hint"):
            lines.append(f"        dica: {check['hint']}")
    summary = report.get("summary")
    if summary:
        lines.extend(("", str(summary)))
    return "\n".join(lines)
