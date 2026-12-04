from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from nexus_avatar import config, personality


class PersonalityTests(unittest.TestCase):
    def test_defaults_when_file_is_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "missing.json"
            with mock.patch.object(config, "PERSONALITY_FILE", missing):
                profile = personality.load_personality()
        self.assertEqual(profile["name"], "Nexus")
        self.assertEqual(profile["theme"], "cyan")

    def test_reads_valid_values_and_ignores_unknown_theme(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "personality.json"
            path.write_text(
                json.dumps(
                    {
                        "name": "  Athena  ",
                        "tone": "calmo",
                        "theme": "desconhecido",
                        "language": "en-US",
                    }
                ),
                encoding="utf-8",
            )
            with mock.patch.object(config, "PERSONALITY_FILE", path):
                profile = personality.load_personality()
                payload = personality.personality_payload()
        self.assertEqual(profile["name"], "Athena")
        self.assertEqual(profile["tone"], "calmo")
        self.assertEqual(profile["theme"], "cyan")
        self.assertEqual(payload["accent"], config.THEME_COLORS["cyan"][0])
        self.assertEqual(payload["model"], config.MODEL)

    def test_invalid_json_falls_back_to_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "personality.json"
            path.write_text("{not json", encoding="utf-8")
            with mock.patch.object(config, "PERSONALITY_FILE", path):
                profile = personality.load_personality()
        self.assertEqual(profile, config.DEFAULT_PERSONALITY)


if __name__ == "__main__":
    unittest.main()
