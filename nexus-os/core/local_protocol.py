"""Protocol helpers wiring login crypto and NHL machine-to-machine exchange."""

from __future__ import annotations

import base64
import binascii
import os

from core.event_store import record_event
from core.login_crypto import LoginCrypto
from language.conversation import NexusMachine, converse
from language.nexuslang import decode


def resolve_login_key(env_value: str | None = None) -> bytes:
    """Resolve a 32-byte key from NEXUS_LOGIN_KEY hex or generate an ephemeral key."""
    raw = os.environ.get("NEXUS_LOGIN_KEY", "") if env_value is None else env_value
    raw = raw.strip()
    if not raw:
        return os.urandom(32)
    try:
        key = bytes.fromhex(raw)
    except ValueError as exc:
        raise ValueError("NEXUS_LOGIN_KEY must be valid hex") from exc
    if len(key) != 32:
        raise ValueError("NEXUS_LOGIN_KEY must decode to 32 bytes")
    return key


def seal_login_payload(plaintext: str, crypto: LoginCrypto) -> dict[str, str]:
    """Encrypt a login payload with AEAD and record a redacted handshake event."""
    if not plaintext:
        raise ValueError("empty login payload")
    sealed = crypto.encrypt(plaintext.encode("utf-8"))
    record_event("auth.login.sealed", {"backend": crypto.backend})
    return {
        "cipher": base64.b64encode(sealed).decode("ascii"),
        "backend": crypto.backend,
    }


def open_login_payload(cipher_b64: str, crypto: LoginCrypto) -> dict[str, str]:
    """Verify and decrypt a sealed login payload with AEAD."""
    try:
        raw = base64.b64decode(cipher_b64.encode("ascii"), validate=True)
    except (UnicodeEncodeError, binascii.Error) as exc:
        raise ValueError("invalid base64 login ciphertext") from exc
    plaintext = crypto.decrypt(raw).decode("utf-8")
    record_event("auth.login.opened", {"backend": crypto.backend})
    return {"plaintext": plaintext, "backend": crypto.backend}


def run_nhl_conversation(
    sender_name: str,
    receiver_name: str,
    arguments: list[str],
) -> dict[str, object]:
    """Execute one machine-to-machine NHL exchange and log it to the event store."""
    if not arguments:
        raise ValueError("at least one NHL argument is required")
    sender = NexusMachine(sender_name)
    receiver = NexusMachine(receiver_name)
    streams = converse(sender, receiver, *arguments)
    decoded = [decode(stream) for stream in streams]
    record_event(
        "nhl.converse",
        {
            "sender": sender_name,
            "receiver": receiver_name,
            "arguments": str(len(streams)),
        },
    )
    return {
        "sender": sender_name,
        "receiver": receiver_name,
        "streams": streams,
        "decoded": decoded,
    }
