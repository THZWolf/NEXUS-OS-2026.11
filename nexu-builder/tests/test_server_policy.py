import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "nexus-os"))
from core.server_policy import ALLOWED_ORIGINS, origin_allowed


class OriginPolicyTests(unittest.TestCase):
    def test_allows_missing_origin_header(self):
        self.assertTrue(origin_allowed(None))

    def test_allows_the_loopback_service_origin(self):
        self.assertTrue(origin_allowed("http://127.0.0.1:8765"))

    def test_rejects_every_other_origin(self):
        for origin in (
            "",
            "http://localhost:8765",
            "http://127.0.0.1:8766",
            "http://evil.example",
            "null",
        ):
            with self.subTest(origin=origin):
                self.assertFalse(origin_allowed(origin))

    def test_allowed_origins_set_is_explicit(self):
        self.assertEqual(ALLOWED_ORIGINS, {None, "http://127.0.0.1:8765"})


if __name__ == "__main__":
    unittest.main()
