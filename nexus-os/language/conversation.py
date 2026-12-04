"""NEXUS machine-to-machine conversation over the Harmony Language (NHL).

Demonstrates the adopted NEXUS language being used as the communication protocol
between two NEXUS machines: each machine encodes its argument stream with the
Harmony Language and the peer decodes it back into a message.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

from language.nexuslang import create_message, decode, encode, is_balanced


@dataclass
class NexusMachine:
    """A NEXUS machine that speaks the Harmony Language."""

    name: str
    inbox: List[List[str]] = field(default_factory=list)

    def send(self, *arguments: str) -> List[List[str]]:
        """Encode arguments into a Harmony Language message (machine -> machine)."""
        return create_message(*arguments)

    def receive(self, message: List[List[str]]) -> None:
        """Receive a Harmony Language message from a peer machine."""
        for argument in message:
            if not is_balanced(argument):
                raise ValueError(f"peer {self.name} received non-harmonic argument")
            self.inbox.append(list(argument))

    def last_received(self) -> str:
        if not self.inbox:
            return ""
        return "".join(self.inbox[-1])


def converse(sender: NexusMachine, receiver: NexusMachine, *arguments: str) -> List[List[str]]:
    """One machine-to-machine conversation turn using the Harmony Language."""
    message = sender.send(*arguments)
    receiver.receive(message)
    return message
