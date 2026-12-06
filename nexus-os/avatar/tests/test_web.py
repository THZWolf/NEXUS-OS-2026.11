from __future__ import annotations

import http.client
import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

from nexus_avatar import config, history, ollama, status, web

FAKE_STATUS = {
    "status": "ok",
    "time": "2026-12-04T12:00:00-03:00",
    "uptime_s": 90,
    "ram_total_mb": 1980,
    "ram_available_mb": 980,
    "ram_used_mb": 1000,
    "ollama": True,
    "globe": True,
    "model": "qwen2.5:0.5b",
    "loaded_model": None,
    "loaded_size_mb": 0,
}


class WebTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        cls._data_patch = mock.patch.object(config, "DATA_DIR", Path(cls._tmp.name))
        cls._data_patch.start()
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), web.AvatarHandler)
        cls.server.daemon_threads = True
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)
        cls._data_patch.stop()
        cls._tmp.cleanup()

    def setUp(self) -> None:
        try:
            history.events_file().unlink()
        except OSError:
            pass

    def _request(
        self, path: str, method: str = "GET", payload: object | None = None
    ) -> tuple[int, dict[str, str], bytes]:
        data = None
        headers: dict[str, str] = {}
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(
            f"http://127.0.0.1:{self.port}{path}",
            data=data,
            headers=headers,
            method=method,
        )
        try:
            with urllib.request.urlopen(request, timeout=5) as response:
                return response.status, dict(response.headers), response.read()
        except urllib.error.HTTPError as exc:
            return exc.code, dict(exc.headers), exc.read()

    def _json(self, path: str, method: str = "GET", payload: object | None = None) -> tuple[int, dict]:
        code, _headers, body = self._request(path, method, payload)
        return code, json.loads(body.decode("utf-8"))

    def test_health(self) -> None:
        code, data = self._json("/health")
        self.assertEqual(code, 200)
        self.assertEqual(data["status"], "ok")
        self.assertEqual(data["avatar"], "Nexus")

    def test_index_and_modules_are_served(self) -> None:
        code, headers, body = self._request("/")
        self.assertEqual(code, 200)
        self.assertIn(b'id="scene"', body)
        self.assertIn(b'id="open-dashboard"', body)
        self.assertTrue(headers["Content-Type"].startswith("text/html"))
        code, headers, body = self._request("/js/scene.js")
        self.assertEqual(code, 200)
        self.assertIn(b"export function initScene", body)
        self.assertTrue(headers["Content-Type"].startswith("text/javascript"))

    @mock.patch.object(status, "system_status", return_value=dict(FAKE_STATUS))
    def test_status_endpoint(self, _status: mock.Mock) -> None:
        code, data = self._json("/api/status")
        self.assertEqual(code, 200)
        self.assertEqual(data["ram_used_mb"], 1000)
        self.assertTrue(data["globe"])

    def test_personality_endpoint(self) -> None:
        code, data = self._json("/api/personality")
        self.assertEqual(code, 200)
        self.assertIn("accent", data)
        self.assertIn("model", data)

    @mock.patch.object(
        web.diagnostics,
        "collect",
        return_value={"status": "ok", "checks": [], "summary": "ok"},
    )
    def test_diagnostics_endpoint(self, _collect: mock.Mock) -> None:
        code, data = self._json("/api/diagnostics")
        self.assertEqual(code, 200)
        self.assertEqual(data["status"], "ok")
        _collect.assert_called_once()

    def test_dashboard_route_serves_html(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "index.html"
            path.write_text("<html><body>dashboard</body></html>", encoding="utf-8")
            with mock.patch.object(config, "DASHBOARD_FILE", path):
                code, headers, body = self._request("/dashboard")
                self.assertEqual(code, 200)
                self.assertIn(b"dashboard", body)
                self.assertTrue(headers["Content-Type"].startswith("text/html"))

    def test_dashboard_missing_returns_404(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(
                config, "DASHBOARD_FILE", Path(tmp) / "missing.html"
            ):
                code, data = self._json("/dashboard")
        self.assertEqual(code, 404)
        self.assertIn("error", data)

    def test_dashboard_script_is_served(self) -> None:
        code, headers, body = self._request("/js/dashboard.js")
        self.assertEqual(code, 200)
        self.assertIn(b"api/diagnostics", body)
        self.assertTrue(headers["Content-Type"].startswith("text/javascript"))

    def test_chat_uses_local_reply_and_records_history(self) -> None:
        code, data = self._json(
            "/api/chat",
            "POST",
            {"messages": [{"role": "user", "content": "Quem é você?"}]},
        )
        self.assertEqual(code, 200)
        self.assertEqual(data["model"], "nexus-local")
        self.assertEqual(data["source"], "local")
        self.assertEqual(data["elapsed_ms"], 0)
        self.assertIn("Nexus", data["reply"])
        code, data = self._json("/api/history")
        self.assertEqual(code, 200)
        self.assertEqual(len(data["messages"]), 2)
        self.assertEqual(data["messages"][0]["role"], "user")

    @mock.patch.object(
        web.ollama,
        "ask_ollama",
        side_effect=ollama.ModelBusyError("modelo ocupado"),
    )
    def test_chat_returns_503_when_model_is_busy(self, _ask: mock.Mock) -> None:
        code, data = self._json(
            "/api/chat",
            "POST",
            {"messages": [{"role": "user", "content": "Explique relatividade."}]},
        )
        self.assertEqual(code, 503)
        self.assertIn("ocupado", data["error"])

    def test_chat_rejects_invalid_payloads(self) -> None:
        cases = (
            {"messages": []},
            {"messages": [{"role": "assistant", "content": "oi"}]},
            {"messages": [{"role": "user", "content": ""}]},
            {"messages": "nope"},
        )
        for payload in cases:
            with self.subTest(payload=payload):
                code, data = self._json("/api/chat", "POST", payload)
                self.assertEqual(code, 400)
                self.assertIn("error", data)

    def test_chat_rejects_invalid_json(self) -> None:
        request = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/api/chat",
            data=b"{oops",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(urllib.error.HTTPError) as caught:
            urllib.request.urlopen(request, timeout=5)
        self.assertEqual(caught.exception.code, 400)

    def test_clear_history(self) -> None:
        history.record_event("a", "b", 0)
        code, data = self._json("/api/clear", "POST", {})
        self.assertEqual(code, 200)
        self.assertTrue(data["ok"])
        code, data = self._json("/api/history")
        self.assertEqual(data["messages"], [])

    def test_unknown_route_and_file(self) -> None:
        self.assertEqual(self._json("/api/nope")[0], 404)
        self.assertEqual(self._request("/nope.html")[0], 404)

    def test_head_health_has_no_body(self) -> None:
        code, headers, body = self._request("/health", "HEAD")
        self.assertEqual(code, 200)
        self.assertEqual(body, b"")
        self.assertGreater(int(headers["Content-Length"]), 0)

    def test_host_and_origin_are_validated(self) -> None:
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        connection.request("GET", "/health", headers={"Host": "evil.example"})
        response = connection.getresponse()
        self.assertEqual(response.status, 403)
        response.read()
        connection.close()

        code, _headers, _body = self._request("/api/clear", "POST", {})
        self.assertEqual(code, 200)
        request = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/api/clear",
            data=b"{}",
            headers={"Content-Type": "application/json", "Origin": "http://evil.example"},
            method="POST",
        )
        with self.assertRaises(urllib.error.HTTPError) as caught:
            urllib.request.urlopen(request, timeout=5)
        self.assertEqual(caught.exception.code, 403)

        request = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/api/clear",
            data=b"{}",
            headers={
                "Content-Type": "application/json",
                "Origin": "http://127.0.0.1:9999",
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=5) as response:
            self.assertEqual(response.status, 200)
            response.read()

    def test_rejected_post_closes_connection_without_corrupting_keepalive(self) -> None:
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        body = json.dumps({"messages": [{"role": "user", "content": "oi"}]})
        connection.request(
            "POST",
            "/api/chat",
            body=body,
            headers={
                "Content-Type": "application/json",
                "Origin": "http://evil.example",
            },
        )
        response = connection.getresponse()
        self.assertEqual(response.status, 403)
        self.assertEqual(response.getheader("Connection"), "close")
        response.read()
        connection.close()


if __name__ == "__main__":
    unittest.main()
