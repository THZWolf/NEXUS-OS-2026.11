"""Tests for the NEXUS machine-to-machine conversation over NHL."""
import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
NEXUS_OS = os.path.join(ROOT, "nexus-os")
if NEXUS_OS not in sys.path:
    sys.path.insert(0, NEXUS_OS)

from language.conversation import NexusMachine, converse


class NexusConversationTests(unittest.TestCase):
    def test_send_encodes_arguments(self):
        a = NexusMachine("A")
        self.assertEqual(a.send("AB", "C"), [["A", "B"], ["C"]])

    def test_receive_stores_inbox(self):
        a = NexusMachine("A")
        b = NexusMachine("B")
        msg = a.send("AB")
        b.receive(msg)
        self.assertEqual(b.inbox, [["A", "B"]])

    def test_last_received_decodes(self):
        a = NexusMachine("A")
        b = NexusMachine("B")
        converse(a, b, "ABC")
        self.assertEqual(b.last_received(), "ABC")

    def test_converse_round_trip(self):
        a = NexusMachine("A")
        b = NexusMachine("B")
        msg = converse(a, b, "AB", "C")
        self.assertEqual(msg, [["A", "B"], ["C"]])
        self.assertEqual(b.last_received(), "C")

    def test_receive_rejects_non_harmonic(self):
        b = NexusMachine("B")
        with self.assertRaises(ValueError):
            b.receive([["F", "F", "F", "F", "F", "F"]])

    def test_two_machines_exchange(self):
        a = NexusMachine("A")
        b = NexusMachine("B")
        converse(a, b, "AB")
        converse(b, a, "C")
        self.assertEqual(a.last_received(), "C")
        self.assertEqual(b.last_received(), "AB")


if __name__ == "__main__":
    unittest.main()
