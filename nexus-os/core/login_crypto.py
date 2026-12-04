"""NEXUS login crypto core.

Stream-cipher core (ChaCha20) with accelerated data exchange for the local login
handshake. The design decision recorded for the new NEXUS: the login transport uses
a flow-based cipher (ChaCha20) and accelerated data exchange so that login payload
transfer stays fast while integrity is enforced via the AEAD construction.

The on-wire format is: nonce (12 bytes) || ciphertext+tag. The nonce is generated
freshly for every seal operation to keep the stream cipher safe.
"""
from __future__ import annotations

import os
from dataclasses import dataclass

try:
    from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
except Exception:  # pragma: no cover - cryptography backend optional at import time
    ChaCha20Poly1305 = None  # type: ignore[assignment]

LOGIN_AAD = b"NEXUS-LOGIN-V1"


@dataclass(frozen=True)
class LoginCryptoConfig:
    """Accelerated exchange parameters for the login stream cipher."""

    name: str = "ChaCha20-Poly1305"
    key_size: int = 32
    nonce_size: int = 12
    tag_size: int = 16


class LoginCrypto:
    """Stream cipher (ChaCha20) with accelerated AEAD data exchange for login."""

    def __init__(self, key: bytes, config: LoginCryptoConfig | None = None) -> None:
        if not key:
            raise ValueError("empty login crypto key")
        if config is None:
            config = LoginCryptoConfig()
        if len(key) != config.key_size:
            raise ValueError("invalid login crypto key size")
        self.config = config
        self._aead = ChaCha20Poly1305(key) if ChaCha20Poly1305 is not None else None

    @property
    def backend(self) -> str:
        return self.config.name if self._aead is not None else "unavailable"

    def encrypt(self, plaintext: bytes, associated_data: bytes = LOGIN_AAD) -> bytes:
        """Accelerated single-shot data exchange: one-shot AEAD seal."""
        if self._aead is None:
            raise RuntimeError("cryptography backend unavailable for NEXUS login crypto")
        nonce = os.urandom(self.config.nonce_size)
        ct = self._aead.encrypt(nonce, plaintext, associated_data)
        return nonce + ct

    def decrypt(self, ciphertext: bytes, associated_data: bytes = LOGIN_AAD) -> bytes:
        """Accelerated single-shot data exchange: one-shot AEAD open."""
        if self._aead is None:
            raise RuntimeError("cryptography backend unavailable for NEXUS login crypto")
        if len(ciphertext) < self.config.nonce_size:
            raise ValueError("ciphertext too short")
        nonce = ciphertext[: self.config.nonce_size]
        ct = ciphertext[self.config.nonce_size:]
        return self._aead.decrypt(nonce, ct, associated_data)
