from __future__ import annotations

import importlib.util
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

GODSEYE_SERVER = Path(__file__).resolve().parents[2] / "godseye" / "server.py"


def load_godseye():
    spec = importlib.util.spec_from_file_location("nexus_godseye_server", GODSEYE_SERVER)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class GodseyeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.module = load_godseye()
        cls._tmp = tempfile.TemporaryDirectory()
        root = Path(cls._tmp.name)
        (root / "assets").mkdir()
        (root / "index.html").write_text("<html>godseye</html>", encoding="utf-8")
        (root / "assets" / "app.js").write_text("console.log('ok');", encoding="utf-8")
        cls._old_root = cls.module.ROOT
        cls._old_index = cls.module.INDEX
        cls.module.ROOT = root
        cls.module.INDEX = root / "index.html"
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), cls.module.GodseyeHandler)
        cls.server.daemon_threads = True
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)
        cls.module.ROOT = cls._old_root
        cls.module.INDEX = cls._old_index
        cls._tmp.cleanup()

    def _request(self, path: str, method: str = "GET"):
        request = urllib.request.Request(
            f"http://127.0.0.1:{self.port}{path}", method=method
        )
        try:
            with urllib.request.urlopen(request, timeout=5) as response:
                return response.status, dict(response.headers), response.read()
        except urllib.error.HTTPError as exc:
            return exc.code, dict(exc.headers), exc.read()

    def test_health(self) -> None:
        code, headers, body = self._request("/health")
        self.assertEqual(code, 200)
        self.assertIn(b'"app": "godseye"', body)
        self.assertEqual(headers["Cache-Control"], "no-store")

    def test_head_health_has_no_body(self) -> None:
        code, headers, body = self._request("/health", "HEAD")
        self.assertEqual(code, 200)
        self.assertEqual(body, b"")
        self.assertGreater(int(headers["Content-Length"]), 0)

    def test_index_is_served_without_cache(self) -> None:
        code, headers, body = self._request("/")
        self.assertEqual(code, 200)
        self.assertIn(b"godseye", body)
        self.assertEqual(headers["Cache-Control"], "no-cache")
        self.assertEqual(headers["X-Content-Type-Options"], "nosniff")

    def test_asset_is_cached(self) -> None:
        code, headers, body = self._request("/assets/app.js")
        self.assertEqual(code, 200)
        self.assertIn(b"console.log", body)
        self.assertEqual(headers["Cache-Control"], "public, max-age=86400")
        self.assertTrue(
            headers.get("Content-Type", headers.get("Content-type", "")).startswith(
                "text/javascript"
            )
        )

    def test_extensionless_route_falls_back_to_index(self) -> None:
        code, _headers, body = self._request("/dashboard")
        self.assertEqual(code, 200)
        self.assertIn(b"godseye", body)

    def test_missing_file_and_directory_listing_are_404(self) -> None:
        self.assertEqual(self._request("/missing.js")[0], 404)
        self.assertEqual(self._request("/assets/")[0], 404)

    def test_path_traversal_is_blocked(self) -> None:
        code, _headers, _body = self._request("/../server.py")
        self.assertEqual(code, 404)

    def test_debug_log_beacon_is_accepted(self) -> None:
        request = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/api/realtime/debug-log",
            data=b'{"message":"teste"}',
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=5) as response:
            self.assertEqual(response.status, 204)
            self.assertEqual(response.read(), b"")
            self.assertEqual(response.headers["Cache-Control"], "no-store")

    def test_unknown_post_is_not_implemented(self) -> None:
        request = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/api/unknown",
            data=b"{}",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(urllib.error.HTTPError) as caught:
            urllib.request.urlopen(request, timeout=5)
        self.assertEqual(caught.exception.code, 501)


if __name__ == "__main__":
    unittest.main()
