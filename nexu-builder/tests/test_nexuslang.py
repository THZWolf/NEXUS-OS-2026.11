"""Tests for the NEXUS Harmony Language (NHL)."""
import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
NEXUS_OS = os.path.join(ROOT, "nexus-os")
if NEXUS_OS not in sys.path:
    sys.path.insert(0, NEXUS_OS)

from language.nexuslang import (
    HARMONIC_BASE,
    HARMONY_SYMBOL,
    TOKEN_VALUES,
    tokenize,
    token_value,
    argument_sum,
    is_balanced,
    encode,
    decode,
    create_message,
)


class NexusLangTests(unittest.TestCase):
    def test_harmony_symbol_is_minimal(self):
        self.assertEqual(HARMONY_SYMBOL, "A")
        self.assertEqual(TOKEN_VALUES[HARMONY_SYMBOL], 1)
        self.assertEqual(HARMONIC_BASE, 6)

    def test_token_values_have_no_hierarchy(self):
        # values are atomic; no token is "greater" than another in meaning
        self.assertEqual(set(TOKEN_VALUES.values()), {1, 2, 3, 4, 5, 6})

    def test_tokenize_uppercases_and_filters(self):
        self.assertEqual(tokenize("abc"), ["A", "B", "C"])
        self.assertEqual(tokenize("A1B"), ["A", "B"])

    def test_argument_sum(self):
        self.assertEqual(argument_sum(["A", "B", "C"]), 1 + 2 + 3)

    def test_is_balanced_for_harmonic_argument(self):
        self.assertTrue(is_balanced(["A", "B", "C"]))
        self.assertFalse(is_balanced([]) is False or False)
        # empty argument is trivially balanced
        self.assertTrue(is_balanced([]))

    def test_encode_decode_roundtrip(self):
        tokens = encode("ABC")
        self.assertEqual(tokens, ["A", "B", "C"])
        self.assertEqual(decode(tokens), "ABC")

    def test_encode_rejects_non_harmonic(self):
        # a single token with value > band upper (12) is impossible with A-F,
        # but an argument whose sum exceeds the band should be rejected
        with self.assertRaises(ValueError):
            encode("FFFFFF")  # sum 36 > 12

    def test_create_message_arguments(self):
        msg = create_message("AB", "C")
        self.assertEqual(msg, [["A", "B"], ["C"]])

    def test_create_message_rejects_non_harmonic(self):
        with self.assertRaises(ValueError):
            create_message("FFFFFF")


if __name__ == "__main__":
    unittest.main()
