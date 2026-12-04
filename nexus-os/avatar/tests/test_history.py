from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from nexus_avatar import config, history


class HistoryTests(unittest.TestCase):
    def test_record_and_read_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(config, "DATA_DIR", Path(tmp)):
                history.record_event("olá", "oi", 0)
                history.record_event("tudo bem?", "tudo", 12)
                messages = history.read_history()
                self.assertTrue(history.events_file().exists())
        self.assertEqual(
            messages,
            [
                {"role": "user", "content": "olá"},
                {"role": "assistant", "content": "oi"},
                {"role": "user", "content": "tudo bem?"},
                {"role": "assistant", "content": "tudo"},
            ],
        )

    def test_read_history_limits_and_skips_invalid_lines(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp)
            path = data / "events.jsonl"
            path.write_text(
                "not json\n"
                + json.dumps({"user": "a", "assistant": "b"})
                + "\n"
                + json.dumps({"user": "c", "assistant": ""})
                + "\n",
                encoding="utf-8",
            )
            with mock.patch.object(config, "DATA_DIR", data):
                messages = history.read_history(limit=3)
        self.assertEqual(
            messages,
            [
                {"role": "user", "content": "a"},
                {"role": "assistant", "content": "b"},
                {"role": "user", "content": "c"},
            ],
        )

    def test_rotation_keeps_previous_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp)
            with mock.patch.object(config, "DATA_DIR", data), mock.patch.object(
                config, "EVENTS_MAX_BYTES", 10
            ):
                history.record_event("primeira", "resposta", 1)
                history.record_event("segunda", "resposta", 1)
                backup = data / "events.jsonl.1"
                self.assertTrue(backup.exists())
                self.assertIn("primeira", backup.read_text(encoding="utf-8"))

    def test_missing_history_is_empty(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(config, "DATA_DIR", Path(tmp)):
                self.assertEqual(history.read_history(), [])


if __name__ == "__main__":
    unittest.main()
