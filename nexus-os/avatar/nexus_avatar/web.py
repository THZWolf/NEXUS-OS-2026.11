"""Servidor HTTP local do Avatar NEXUS (loopback, biblioteca padrão)."""

from __future__ import annotations

import json
import re
import sys
import threading
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from . import (
    config,
    diagnostics,
    history,
    ollama,
    personality,
    quick_replies,
    status,
)
from .util import now_iso


def resolve_static(path: str) -> tuple[Path, str] | None:
    """Mapeia uma URL para um arquivo estático permitido.

    Aceita os arquivos da lista branca e módulos ``.js`` dentro de ``js/``.
    Rejeita traversal, symlinks para fora da raiz e qualquer outra extensão.
    """
    clean = path.lstrip("/")
    if clean in ("", "index.html"):
        clean = "index.html"
    base = config.BASE_DIR.resolve()

    if clean in config.STATIC_FILES:
        candidate = config.BASE_DIR / clean
        content_type = config.STATIC_FILES[clean]
    elif clean.startswith(f"{config.STATIC_SCRIPT_DIR}/"):
        script_root = (config.BASE_DIR / config.STATIC_SCRIPT_DIR).resolve()
        candidate = config.BASE_DIR / clean
        if candidate.suffix != ".js":
            return None
        try:
            candidate.resolve().relative_to(script_root)
        except (OSError, ValueError):
            return None
        content_type = config.STATIC_SCRIPT_TYPE
    else:
        return None

    try:
        resolved = candidate.resolve()
        resolved.relative_to(base)
    except (OSError, ValueError):
        return None
    if not resolved.is_file():
        return None
    return resolved, content_type


def _clean_messages(raw: object) -> list[dict]:
    if not isinstance(raw, list):
        return []
    cleaned: list[dict] = []
    for item in raw[-config.MAX_HISTORY_MESSAGES :]:
        if not isinstance(item, dict):
            continue
        role = item.get("role")
        content = item.get("content")
        if role not in ("user", "assistant") or not isinstance(content, str):
            continue
        content = content.strip()
        if not content:
            continue
        cleaned.append(
            {"role": role, "content": content[: config.MAX_MESSAGE_CHARS]}
        )
    return cleaned


class AvatarHandler(BaseHTTPRequestHandler):
    server_version = "NexusAvatar/2.0"
    protocol_version = "HTTP/1.1"

    # ---------- respostas ----------
    def _send(self, code: int, body: bytes, content_type: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cache-Control", "no-store")
        if code >= 400:
            # Fecha a conexão em erros: um corpo de POST não lido não pode
            # contaminar a próxima requisição no mesmo keep-alive.
            self.send_header("Connection", "close")
            self.close_connection = True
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

    # ---------- validação ----------
    def _host_ok(self) -> bool:
        host = (self.headers.get("Host") or "").split(":")[0].strip().lower()
        return host in ("127.0.0.1", "localhost", "")

    def _origin_ok(self) -> bool:
        origin = (self.headers.get("Origin") or "").strip().lower()
        if not origin:
            return True
        parsed = urlsplit(origin)
        return (
            parsed.scheme in ("http", "https")
            and parsed.hostname in ("127.0.0.1", "localhost")
        )

    def _body_json(self) -> dict:
        try:
            length = int(self.headers.get("Content-Length") or "0")
        except ValueError:
            length = 0
        if length <= 0 or length > config.MAX_BODY:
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
            profile = personality.load_personality()
            self._json(
                200,
                {"status": "ok", "avatar": profile["name"], "model": config.MODEL},
            )
            return
        if path == "/api/status":
            self._json(200, status.system_status())
            return
        if path == "/api/personality":
            self._json(200, personality.personality_payload())
            return
        if path == "/api/history":
            self._json(200, {"messages": history.read_history()})
            return
        if path == "/api/diagnostics":
            self._diagnostics()
            return
        if path in ("/dashboard", "/dashboard.html"):
            self._dashboard()
            return
        static = resolve_static(path)
        if static is None:
            self._error(404, "Arquivo não encontrado.")
            return
        file_path, content_type = static
        try:
            body = file_path.read_bytes()
        except OSError:
            self._error(404, "Arquivo não encontrado.")
            return
        self._send(200, body, content_type)

    def do_HEAD(self) -> None:  # noqa: N802
        self.do_GET()

    def do_POST(self) -> None:  # noqa: N802
        if not self._host_ok() or not self._origin_ok():
            self._error(403, "Origem não permitida.")
            return
        path = self.path.split("?", 1)[0]
        if path == "/api/warm":
            threading.Thread(target=ollama.warm_model, daemon=True).start()
            self._json(202, {"warming": True})
            return
        if path == "/api/clear":
            self._clear_history()
            return
        if path == "/api/chat":
            self._chat()
            return
        self._error(404, "Rota não encontrada.")

    def _clear_history(self) -> None:
        try:
            history.events_file().unlink(missing_ok=True)
        except OSError as exc:
            self._error(500, f"Não foi possível limpar o histórico: {exc}")
            return
        self._json(200, {"ok": True})

    def _diagnostics(self) -> None:
        try:
            report = diagnostics.collect()
        except Exception as exc:  # noqa: BLE001 - diagnóstico nunca derruba o servidor
            self._error(500, f"Falha ao executar o diagnóstico: {exc}")
            return
        self._json(200, report)

    def _dashboard(self) -> None:
        try:
            body = config.DASHBOARD_FILE.read_bytes()
        except OSError:
            self._error(
                404,
                "Dashboard não encontrado. Rode o instalador do módulo 3D para "
                f"integrá-lo em {config.DASHBOARD_FILE}.",
            )
            return
        self._send(200, body, "text/html; charset=utf-8")

    def _chat(self) -> None:
        try:
            data = self._body_json()
        except ValueError as exc:
            self._error(400, str(exc))
            return
        messages = _clean_messages(data.get("messages"))
        if not messages or messages[-1].get("role") != "user":
            self._error(400, "Envie ao menos uma mensagem do usuário.")
            return

        user_text = messages[-1]["content"]
        local = quick_replies.quick_reply(user_text)
        if local is not None:
            history.record_event(user_text, local, 0)
            self._json(
                200,
                {
                    "reply": local,
                    "model": "nexus-local",
                    "source": "local",
                    "elapsed_ms": 0,
                    "ts": now_iso(),
                },
            )
            return

        try:
            reply, elapsed_ms = ollama.ask_ollama(messages)
        except ollama.ModelBusyError as exc:
            self._error(503, str(exc))
            return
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

        history.record_event(user_text, reply, elapsed_ms)
        self._json(
            200,
            {
                "reply": reply,
                "model": config.MODEL,
                "source": "model",
                "elapsed_ms": elapsed_ms,
                "ts": now_iso(),
            },
        )

    def log_message(self, fmt: str, *args) -> None:  # noqa: A003
        message = fmt % args
        if re.search(r"\s(4\d\d|5\d\d)\s", message):
            print(f"avatar: {self.address_string()} {message}", file=sys.stderr)


def main() -> int:
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer((config.HOST, config.PORT), AvatarHandler)
    server.daemon_threads = True
    server.request_queue_size = 16
    print(
        f"avatar: http://{config.HOST}:{config.PORT} (modelo {config.MODEL})",
        file=sys.stderr,
        flush=True,
    )
    if config.WARM_ON_START:
        threading.Thread(target=ollama.warm_model, daemon=True).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0
