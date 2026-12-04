"""Tests for the NEXUS local protocol helpers (login crypto wire + NHL)."""
import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
NEXUS_OS = os.path.join(ROOT, "nexus-os")
if NEXUS_OS not in sys.path:
    sys.path.insert(0, NEXUS_OS)

from core.local_protocol import (
    LoginCrypto,
    resolve_login_key,
    seal_login_payload,
    open_login_payload,
    run_nhl_conversation,
)


class LocalProtocolTests(unittest.TestCase):
    def setUp(self):
        self.crypto = LoginCrypto(os.urandom(32))

    def test_resolve_login_key_ephemeral_default(self):
        key = resolve_login_key("")
        self.assertEqual(len(key), 32)

    def test_resolve_login_key_from_hex(self):
        key = bytes.fromhex("00" * 32)
        resolved = resolve_login_key("00" * 32)
        self.assertEqual(resolved, key)

    def test_resolve_login_key_invalid_hex(self):
        with self.assertRaises(ValueError):
            resolve_login_key("zz")

    def test_resolve_login_key_wrong_size(self):
        with self.assertRaises(ValueError):
            resolve_login_key("00" * 16)

    def test_seal_open_roundtrip(self):
        sealed = seal_login_payload("nexus-login-payload", self.crypto)
        opened = open_login_payload(sealed["cipher"], self.crypto)
        self.assertEqual(opened["plaintext"], "nexus-login-payload")

    def test_seal_tampered_fails(self):
        sealed = seal_login_payload("nexus-login-payload", self.crypto)
        cipher = bytearray(__import__("base64").b64decode(sealed["cipher"]))
        cipher[0] ^= 0xFF
        tampered = __import__("base64").b64encode(bytes(cipher)).decode("ascii")
        with self.assertRaises(Exception):
            open_login_payload(tampered, self.crypto)

    def test_wrong_key_fails(self):
        other = LoginCrypto(os.urandom(32))
        sealed = seal_login_payload("nexus-login-payload", self.crypto)
        with self.assertRaises(Exception):
            open_login_payload(sealed["cipher"], other)

    def test_nhl_converse_roundtrip(self):
        result = run_nhl_conversation("machine-a", "machine-b", ["AB", "C"])
        self.assertEqual(result["sender"], "machine-a")
        self.assertEqual(result["receiver"], "machine-b")
        self.assertEqual(result["decoded"], ["AB", "C"])

    def test_nhl_converse_rejects_empty(self):
        with self.assertRaises(ValueError):
            run_nhl_conversation("machine-a", "machine-b", [])

    def test_empty_payload_fails(self):
        with self.assertRaises(ValueError):
            seal_login_payload("", self.crypto)


if __name__ == "__main__":
    unittest.main()
