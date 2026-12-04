"""Tests for the NEXUS login crypto core."""
import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
NEXUS_OS = os.path.join(ROOT, "nexus-os")
if NEXUS_OS not in sys.path:
    sys.path.insert(0, NEXUS_OS)

from core.login_crypto import LoginCrypto, LoginCryptoConfig, LOGIN_AAD

try:
    from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
    HAS_CRYPTO = True
except Exception:
    HAS_CRYPTO = False


@unittest.skipUnless(HAS_CRYPTO, "cryptography backend not available")
class LoginCryptoTests(unittest.TestCase):
    def setUp(self):
        self.key = os.urandom(32)
        self.crypto = LoginCrypto(self.key)

    def test_backend_name(self):
        self.assertEqual(self.crypto.backend, "ChaCha20-Poly1305")

    def test_encrypt_decrypt_roundtrip(self):
        plaintext = b"nexus-login-payload"
        ct = self.crypto.encrypt(plaintext)
        self.assertEqual(self.crypto.decrypt(ct), plaintext)

    def test_ciphertext_differs_from_plaintext(self):
        plaintext = b"nexus-login-payload"
        ct = self.crypto.encrypt(plaintext)
        self.assertNotEqual(ct, plaintext)

    def test_wrong_key_fails(self):
        plaintext = b"nexus-login-payload"
        ct = self.crypto.encrypt(plaintext)
        other = LoginCrypto(os.urandom(32))
        with self.assertRaises(Exception):
            other.decrypt(ct)

    def test_tampered_ciphertext_fails(self):
        plaintext = b"nexus-login-payload"
        ct = bytearray(self.crypto.encrypt(plaintext))
        ct[0] ^= 0xFF
        with self.assertRaises(Exception):
            self.crypto.decrypt(bytes(ct))

    def test_custom_aad(self):
        plaintext = b"nexus-login-payload"
        aad = b"custom-aad"
        ct = self.crypto.encrypt(plaintext, associated_data=aad)
        self.assertEqual(self.crypto.decrypt(ct, associated_data=aad), plaintext)
        with self.assertRaises(Exception):
            self.crypto.decrypt(ct, associated_data=b"wrong-aad")

    def test_invalid_key_size(self):
        with self.assertRaises(ValueError):
            LoginCrypto(b"short")
        with self.assertRaises(ValueError):
            LoginCrypto(b"")

    def test_config_key_size(self):
        cfg = LoginCryptoConfig(key_size=32)
        crypto = LoginCrypto(self.key, config=cfg)
        self.assertEqual(crypto.backend, "ChaCha20-Poly1305")


if __name__ == "__main__":
    unittest.main()
