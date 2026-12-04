#!/usr/bin/env python3
"""NEXUS Avatar — interface 3D local + ponte segura para o Ollama.

Roda apenas em 127.0.0.1, sem dependências externas (somente biblioteca padrão).
Não envia nada para a internet: o único backend é o Ollama local.
"""

from __future__ import annotations

import json
import os
import re
import socket
import sys
import threading
import time
import unicodedata
import urllib.error
import urllib.request
from collections import deque
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOST = "127.0.0.1"
PORT = int(os.environ.get("NEXUS_AVATAR_PORT", "8766"))
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = Path(os.environ.get("NEXUS_AVATAR_DATA", "/var/lib/nexus-os/avatar"))
EVENTS_FILE = DATA_DIR / "events.jsonl"
PERSONALITY_FILE = Path(
    os.environ.get("NEXUS_PERSONALITY_FILE", "/etc/nexus-os/personality.json")
)
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
MODEL = os.environ.get("NEXUS_AVATAR_MODEL", "qwen2.5:0.5b")
GODSEYE_PORT = int(os.environ.get("NEXUS_GODSEYE_PORT", "3001"))

MAX_BODY = 64 * 1024
MAX_MESSAGE_CHARS = 500
MAX_HISTORY_MESSAGES = 4
REQUEST_TIMEOUT = 240
KEEP_ALIVE = "20m"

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

_warm_lock = threading.Lock()
_warm_started = False


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def load_personality() -> dict:
    profile = dict(DEFAULT_PERSONALITY)
    try:
        raw = json.loads(PERSONALITY_FILE.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            for key in ("name", "language", "tone", "theme"):
                value = raw.get(key)
                if isinstance(value, str) and value.strip():
                    profile[key] = value.strip()
    except (OSError, json.JSONDecodeError):
        pass
    if profile.get("theme") not in THEME_COLORS:
        profile["theme"] = "cyan"
    return profile


def personality_payload() -> dict:
    profile = load_personality()
    accent, glow = THEME_COLORS[profile["theme"]]
    return {
        "name": profile["name"],
        "theme": profile["theme"],
        "accent": accent,
        "glow": glow,
        "model": MODEL,
        "language": "pt-BR",
    }


def _port_open(port: int, timeout: float = 0.25) -> bool:
    try:
        with socket.create_connection((HOST, port), timeout=timeout):
            return True
    except OSError:
        return False


def _read_meminfo() -> tuple[int, int]:
    total = available = 0
    try:
        for line in Path("/proc/meminfo").read_text(encoding="ascii").splitlines():
            if line.startswith("MemTotal:"):
                total = int(line.split()[1]) // 1024
            elif line.startswith("MemAvailable:"):
                available = int(line.split()[1]) // 1024
    except (OSError, ValueError, IndexError):
        pass
    return total, available


def _uptime_seconds() -> int:
    try:
        return int(float(Path("/proc/uptime").read_text(encoding="ascii").split()[0]))
    except (OSError, ValueError, IndexError):
        return 0


def _ollama_ps() -> dict | None:
    try:
        request = urllib.request.Request(f"{OLLAMA_URL}/api/ps", method="GET")
        with urllib.request.urlopen(request, timeout=1.2) as response:
            data = json.loads(response.read().decode("utf-8"))
        models = data.get("models") or []
        if models:
            first = models[0]
            return {
                "name": first.get("name") or first.get("model"),
                "size_mb": round(int(first.get("size") or 0) / (1024 * 1024)),
            }
    except (OSError, ValueError, urllib.error.URLError):
        pass
    return None


def system_status() -> dict:
    total, available = _read_meminfo()
    loaded = _ollama_ps()
    return {
        "status": "ok",
        "time": now_iso(),
        "uptime_s": _uptime_seconds(),
        "ram_total_mb": total,
        "ram_available_mb": available,
        "ram_used_mb": max(total - available, 0),
        "ollama": _port_open(11434),
        "globe": _port_open(GODSEYE_PORT),
        "model": MODEL,
        "loaded_model": loaded["name"] if loaded else None,
        "loaded_size_mb": loaded["size_mb"] if loaded else 0,
    }


def system_prompt() -> str:
    profile = load_personality()
    status = system_status()
    globe = "online" if status["globe"] else "offline"
    loaded = "carregado" if status["loaded_model"] else "ocioso"
    return (
        f"Você é {profile['name']}, o avatar de inteligência artificial local do NEXUS OS 2026.11. "
        f"Fale em português do Brasil, com tom {profile.get('tone', 'claro e objetivo')}. "
        "Você roda 100% offline neste computador, usando o modelo qwen2.5:0.5b via Ollama; "
        "não é um serviço de nuvem e não envia dados para fora. "
        "Responda em até quatro frases curtas, a menos que o usuário peça detalhes. "
        "Se não souber algo ou não tiver acesso a um dado, diga isso com honestidade; nunca invente. "
        "Apps locais: Avatar NEXUS (esta página), God's Eye View (globo 3D em http://127.0.0.1:3001), "
        "OpenJarvis (chat no terminal) e Personalizar NEXUS (temas e papéis de parede). "
        f"Contexto agora: {status['ram_used_mb']} MB de {status['ram_total_mb']} MB em uso, "
        f"globo 3D {globe}, modelo {loaded}, hora {status['time'][11:16]}."
    )


def _normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text.lower())
    return "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")


def quick_reply(text: str) -> str | None:
    """Respostas locais e verificáveis para intenções comuns (sem modelo)."""
    normalized = _normalize(text)
    compact = re.sub(r"[^a-z0-9]", "", normalized)
    words = set(re.findall(r"[a-z0-9]+", normalized))

    if any(
        key in compact
        for key in (
            "quemevoce",
            "quemevoce",
            "quemeevoce",
            "quemeevoce",
            "quemevc",
            "quemsoueu",
            "seunome",
            "qualoseunome",
            "oquevocee",
            "voceeumnpc",
            "voceeumrobo",
        )
    ):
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
        status = system_status()
        loaded = "carregado" if status["loaded_model"] else "ocioso"
        globe = "online" if status["globe"] else "offline"
        minutes = status["uptime_s"] // 60
        return (
            f"Estado atual: {status['ram_used_mb']} MB de {status['ram_total_mb']} MB de RAM "
            f"em uso, uptime de {minutes} minutos, Ollama {'online' if status['ollama'] else 'offline'}, "
            f"modelo {loaded} e God's Eye {globe}. Tudo roda localmente neste computador."
        )

    if "globo" in words or "godseye" in compact or ("god" in words and "eye" in words):
        return (
            "O God's Eye View é o globo 3D local do NEXUS OS, em http://127.0.0.1:3001. "
            "Ele usa Cesium para renderizar a Terra e roda no seu computador, sem enviar "
            "dados para fora. Abra pelo ícone 'God's Eye View 3D' na área de trabalho — "
            "use um app 3D por vez para manter a fluidez."
        )

    if "seguranca" in words or "seguranca" in compact:
        return (
            "Use senhas longas e únicas, mantenha o sistema atualizado, ative o bloqueio de "
            "tela e evite abrir anexos ou executáveis de origem desconhecida. Para analisar "
            "tráfego, o Suricata está instalado e pode ser iniciado sob demanda."
        )

    if (
        compact in ("oi", "ola", "bomdia", "boatarde", "boanoite", "eai", "opa")
        or (
            len(compact) <= 30
            and compact.startswith(("oi", "ola", "bomdia", "boatarde", "boanoite", "opa"))
        )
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


def _rotate_events() -> None:
    try:
        if EVENTS_FILE.exists() and EVENTS_FILE.stat().st_size > 1_000_000:
            backup = EVENTS_FILE.with_suffix(".jsonl.1")
            if backup.exists():
                backup.unlink()
            EVENTS_FILE.rename(backup)
    except OSError:
        pass


def record_event(user: str, assistant: str, elapsed_ms: int) -> None:
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        _rotate_events()
        record = {
            "ts": now_iso(),
            "user": user,
            "assistant": assistant,
            "elapsed_ms": elapsed_ms,
            "model": MODEL,
        }
        with EVENTS_FILE.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    except OSError as exc:
        print(f"avatar: could not record event: {exc}", file=sys.stderr)


def read_history(limit: int = 6) -> list[dict]:
    if not EVENTS_FILE.exists():
        return []
    try:
        with EVENTS_FILE.open("r", encoding="utf-8", errors="replace") as handle:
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
            messages.append({"role": "user", "content": user[:MAX_MESSAGE_CHARS]})
        if isinstance(assistant, str) and assistant:
            messages.append({"role": "assistant", "content": assistant[:MAX_MESSAGE_CHARS]})
    return messages


def _clean_messages(raw: object) -> list[dict]:
    if not isinstance(raw, list):
        return []
    cleaned: list[dict] = []
    for item in raw[-MAX_HISTORY_MESSAGES:]:
        if not isinstance(item, dict):
            continue
        role = item.get("role")
        content = item.get("content")
        if role not in ("user", "assistant") or not isinstance(content, str):
            continue
        content = content.strip()
        if not content:
            continue
        cleaned.append({"role": role, "content": content[:MAX_MESSAGE_CHARS]})
    return cleaned


def ask_ollama(messages: list[dict]) -> tuple[str, int]:
    payload = {
        "model": MODEL,
        "stream": False,
        "keep_alive": KEEP_ALIVE,
        "options": {
            "temperature": 0.45,
            "top_p": 0.85,
            "repeat_penalty": 1.1,
            "num_predict": 140,
            "num_ctx": 1024,
        },
        "messages": [{"role": "system", "content": system_prompt()}, *messages],
    }
    request = urllib.request.Request(
        f"{OLLAMA_URL}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    started = time.monotonic()
    with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT) as response:
        data = json.loads(response.read().decode("utf-8"))
    elapsed_ms = int((time.monotonic() - started) * 1000)
    message = data.get("message") or {}
    reply = message.get("content") if isinstance(message, dict) else ""
    reply = reply.strip() if isinstance(reply, str) else ""
    if not reply:
        raise ValueError("O modelo local retornou uma resposta vazia.")
    return reply, elapsed_ms


def _warm_model() -> None:
    global _warm_started
    with _warm_lock:
        if _warm_started:
            return
        _warm_started = True
    payload = {
        "model": MODEL,
        "prompt": "ok",
        "stream": False,
        "keep_alive": KEEP_ALIVE,
        "options": {"num_predict": 1, "num_ctx": 1024},
    }
    try:
        request = urllib.request.Request(
            f"{OLLAMA_URL}/api/generate",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT):
            pass
        print("avatar: modelo pré-aquecido", file=sys.stderr)
    except Exception as exc:  # noqa: BLE001 - pré-aquecimento é best-effort
        print(f"avatar: pré-aquecimento falhou: {exc}", file=sys.stderr)
    finally:
        with _warm_lock:
            _warm_started = False


class AvatarHandler(BaseHTTPRequestHandler):
    server_version = "NexusAvatar/1.0"
    protocol_version = "HTTP/1.1"

    # ---------- utilidades ----------
    def _send(self, code: int, body: bytes, content_type: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

    def _json(self, code: int, payload: object) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self._send(code, body, "application/json; charset=utf-8")

    def _error(self, code: int, message: str) -> None:
        self._json(code, {"error": message})

    def _host_ok(self) -> bool:
        host = (self.headers.get("Host") or "").split(":")[0].strip().lower()
        return host in ("127.0.0.1", "localhost", "")

    def _origin_ok(self) -> bool:
        origin = (self.headers.get("Origin") or "").strip().lower()
        return origin in ("", f"http://127.0.0.1:{PORT}", f"http://localhost:{PORT}")

    def _body_json(self) -> dict:
        try:
            length = int(self.headers.get("Content-Length") or "0")
        except ValueError:
            length = 0
        if length <= 0 or length > MAX_BODY:
            raise ValueError("Corpo da requisição inválido.")
        raw = self.rfile.read(length)
        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError("JSON inválido.") from exc
        if not isinstance(data, dict):
            raise ValueError("JSON inválido.")
        return data

    # ---------- rotas ----------
    def do_GET(self) -> None:  # noqa: N802
        if not self._host_ok():
            self._error(403, "Host não permitido.")
            return
        path = self.path.split("?", 1)[0]
        if path == "/health":
            profile = load_personality()
            self._json(200, {"status": "ok", "avatar": profile["name"], "model": MODEL})
            return
        if path == "/api/status":
            self._json(200, system_status())
            return
        if path == "/api/personality":
            self._json(200, personality_payload())
            return
        if path == "/api/history":
            self._json(200, {"messages": read_history()})
            return
        filename = "index.html" if path in ("/", "/index.html") else path.lstrip("/")
        if filename not in STATIC_FILES:
            self._error(404, "Arquivo não encontrado.")
            return
        try:
            body = (BASE_DIR / filename).read_bytes()
        except OSError:
            self._error(404, "Arquivo não encontrado.")
            return
        self._send(200, body, STATIC_FILES[filename])

    def do_HEAD(self) -> None:  # noqa: N802
        self.do_GET()

    def do_POST(self) -> None:  # noqa: N802
        if not self._host_ok() or not self._origin_ok():
            self._error(403, "Origem não permitida.")
            return
        path = self.path.split("?", 1)[0]
        if path == "/api/warm":
            threading.Thread(target=_warm_model, daemon=True).start()
            self._json(202, {"warming": True})
            return
        if path == "/api/clear":
            try:
                EVENTS_FILE.unlink(missing_ok=True)
            except OSError as exc:
                self._error(500, f"Não foi possível limpar o histórico: {exc}")
                return
            self._json(200, {"ok": True})
            return
        if path != "/api/chat":
            self._error(404, "Rota não encontrada.")
            return
        try:
            data = self._body_json()
        except ValueError as exc:
            self._error(400, str(exc))
            return
        messages = _clean_messages(data.get("messages"))
        if not messages or messages[-1].get("role") != "user":
            self._error(400, "Envie ao menos uma mensagem do usuário.")
            return
        local = quick_reply(messages[-1]["content"])
        if local is not None:
            record_event(messages[-1]["content"], local, 0)
            self._json(
                200,
                {
                    "reply": local,
                    "model": "nexus-local",
                    "elapsed_ms": 0,
                    "ts": now_iso(),
                },
            )
            return
        try:
            reply, elapsed_ms = ask_ollama(messages)
        except urllib.error.HTTPError as exc:
            detail = ""
            try:
                body = exc.read().decode("utf-8", "replace")
                parsed = json.loads(body)
                detail = str(parsed.get("error") or body)[:300]
            except Exception:  # noqa: BLE001
                detail = str(exc)
            self._error(503, f"O modelo local recusou a requisição: {detail}")
            return
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            self._error(
                503,
                "Não consegui falar com o Ollama em 127.0.0.1:11434. "
                f"Verifique o serviço com 'systemctl status ollama'. Detalhe: {exc}",
            )
            return
        except ValueError as exc:
            self._error(502, str(exc))
            return
        record_event(messages[-1]["content"], reply, elapsed_ms)
        self._json(
            200,
            {
                "reply": reply,
                "model": MODEL,
                "elapsed_ms": elapsed_ms,
                "ts": now_iso(),
            },
        )

    def log_message(self, fmt: str, *args) -> None:  # noqa: A003
        message = fmt % args
        if re.search(r"\s(4\d\d|5\d\d)\s", message):
            print(f"avatar: {self.address_string()} {message}", file=sys.stderr)


def main() -> int:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer((HOST, PORT), AvatarHandler)
    server.daemon_threads = True
    print(f"avatar: http://{HOST}:{PORT} (modelo {MODEL})", file=sys.stderr, flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
