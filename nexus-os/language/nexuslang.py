"""NEXUS Harmony Language (NHL) — minimal machine-to-machine communication core.

Implements the founding principle of the new NEXUS language: communication between
machines requires harmony of values, not a hierarchy of characters, plus balance and
cohesion of the arguments of the machine's intelligence.
"""

from __future__ import annotations

HARMONIC_BASE = 6  # first perfect number: the harmonizing value base.
HARMONY_SYMBOL = "A"  # minimal single-character symbol: value 1, size 1, smallest & minimal.
TOKEN_VALUES = {"A": 1, "B": 2, "C": 3, "D": 4, "E": 5, "F": 6}
HARMONIC_BAND = (0, 2 * HARMONIC_BASE)


def tokenize(text: str) -> list[str]:
    """Split a human/agent message into harmony tokens (single chars of the alphabet)."""
    return [ch for ch in text.upper() if ch in TOKEN_VALUES]


def token_value(token: str) -> int:
    """Atomic value of a token; no hierarchy, only values."""
    return TOKEN_VALUES[token]


def argument_sum(tokens: list[str]) -> int:
    """Cohesion: balanced sum of the argument's token values."""
    return sum(token_value(t) for t in tokens)


def is_balanced(tokens: list[str]) -> bool:
    """A message argument is harmonious when its tokens stay in the harmonic band."""
    return all(HARMONIC_BASE * 0 <= token_value(t) <= HARMONIC_BAND[1] for t in tokens) and (
        argument_sum(tokens) <= HARMONIC_BAND[1]
    )


def encode(message: str) -> list[str]:
    """Encode a machine-to-machine message into a balanced token stream."""
    tokens = tokenize(message)
    if not is_balanced(tokens):
        raise ValueError("message argument is not harmonious")
    return tokens


def decode(tokens: list[str]) -> str:
    """Decode a token stream back into a message."""
    return "".join(tokens)


def create_message(*arguments: str) -> list[list[str]]:
    """Create a message from balanced arguments (conversations are argument streams)."""
    streams: list[list[str]] = []
    for argument in arguments:
        tokens = tokenize(argument)
        if not is_balanced(tokens):
            raise ValueError("message argument is not harmonious")
        streams.append(tokens)
    return streams
