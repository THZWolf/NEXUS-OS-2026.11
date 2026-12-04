#!/usr/bin/env python3
"""God's Eye View — servidor estático local do build 3D (somente loopback)."""

from __future__ import annotations

import json
import mimetypes
import os
import re
import sys
import urllib.parse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(os.environ.get("GODSEYE_ROOT", "/var/lib/nexus-os/godseye/dist")).resolve()
HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "3001"))
INDEX = ROOT / "index.html"

mimetypes.add_type("text/javascript", ".js")
mimetypes.add_type("text/javascript", ".mjs")
mimetypes.add_type("application/wasm", ".wasm")
mimetypes.add_type("model/gltf-binary", ".glb")
mimetypes.add_type("model/gltf+json", ".gltf")
mimetypes.add_type("image/ktx2", ".ktx2")
mimetypes.add_type("image/webp", ".webp")
mimetypes.add_type("font/woff2", ".woff2")
mimetypes.add_type("application/manifest+json", ".webmanifest")

CACHEABLE_PREFIXES = (
    "/assets/",
    "/cesium/",
    "/models/",
    "/sprites/",
    "/icons/",
    "/events/",
    "/data/",
)

# Endpoint de telemetria de depuração usado pelo próprio app (sendBeacon).
DEBUG_LOG_PATH = "/api/realtime/debug-log"
MAX_DEBUG_BODY = 64 * 1024


def is_cacheable(path: str) -> bool:
    return path.startswith(CACHEABLE_PREFIXES)


class GodseyeHandler(SimpleHTTPRequestHandler):
    server_version = "NexusGodseye/2.0"
    protocol_version = "HTTP/1.1"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def _health_body(self) -> bytes:
        return json.dumps(
            {"status": "ok", "app": "godseye", "root": str(ROOT)},
            ensure_ascii=False,
        ).encode("utf-8")

    def _send_health(self) -> None:
        body = self._health_body()
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        if urllib.parse.urlparse(self.path).path == "/health":
            self._send_health()
            return
        super().do_GET()

    def do_HEAD(self) -> None:  # noqa: N802
        if urllib.parse.urlparse(self.path).path == "/health":
            self._send_health()
            return
        super().do_HEAD()

    def _discard_body(self) -> None:
        try:
            length = int(self.headers.get("Content-Length") or "0")
        except ValueError:
            length = 0
        if 0 < length <= MAX_DEBUG_BODY:
            try:
                self.rfile.read(length)
            except OSError:
                pass
        elif length > MAX_DEBUG_BODY:
            self.close_connection = True

    def do_POST(self) -> None:  # noqa: N802
        if urllib.parse.urlparse(self.path).path == DEBUG_LOG_PATH:
            self._discard_body()
            self.send_response(204)
            self.send_header("Content-Length", "0")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            return
        self.send_error(501, "Unsupported method")

    def end_headers(self) -> None:
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        path = urllib.parse.urlparse(self.path).path
        if is_cacheable(path):
            self.send_header("Cache-Control", "public, max-age=86400")
        else:
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def translate_path(self, path: str) -> str:
        resolved = super().translate_path(path)
        if not os.path.exists(resolved) and not os.path.splitext(resolved)[1]:
            return str(INDEX)
        return resolved

    def list_directory(self, path):  # noqa: A003
        self.send_error(404, "Not found")
        return None

    def log_message(self, fmt: str, *args) -> None:  # noqa: A003
        message = fmt % args
        if re.search(r"\s(4\d\d|5\d\d)\s", message):
            print(f"godseye: {self.address_string()} {message}", file=sys.stderr)


def main() -> int:
    if not INDEX.exists():
        print(f"godseye: build não encontrado em {INDEX}", file=sys.stderr)
        return 1
    server = ThreadingHTTPServer((HOST, PORT), GodseyeHandler)
    server.daemon_threads = True
    print(f"godseye: http://{HOST}:{PORT} ({ROOT})", file=sys.stderr, flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
