import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "nexus-os"))
from ai import personality
from core.profile_schema import THEME_COLORS


class LoadPersonalityTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.original_file = personality.PERSONALITY_FILE

    def tearDown(self):
        personality.PERSONALITY_FILE = self.original_file
        self.temporary.cleanup()

    def write(self, content):
        personality.PERSONALITY_FILE = self.root / "personality.json"
        personality.PERSONALITY_FILE.write_text(content, encoding="utf-8")

    def test_loads_valid_personality(self):
        self.write(json.dumps({"name": "Nexus", "theme": "cyan"}))
        self.assertEqual(
            personality.load_personality(),
            {"name": "Nexus", "theme": "cyan"},
        )

    def test_rejects_missing_file(self):
        personality.PERSONALITY_FILE = self.root / "absent.json"
        with self.assertRaisesRegex(RuntimeError, "Cannot load avatar personality"):
            personality.load_personality()

    def test_rejects_invalid_json(self):
        self.write("{broken")
        with self.assertRaisesRegex(RuntimeError, "Cannot load avatar personality"):
            personality.load_personality()

    def test_rejects_unsupported_theme(self):
        self.write(json.dumps({"name": "Nexus", "theme": "neon"}))
        with self.assertRaisesRegex(
            RuntimeError, "must contain a name and a supported theme"
        ):
            personality.load_personality()

    def test_rejects_non_string_name(self):
        self.write(json.dumps({"name": 7, "theme": "cyan"}))
        with self.assertRaisesRegex(
            RuntimeError, "must contain a name and a supported theme"
        ):
            personality.load_personality()


class RenderInterfaceTests(unittest.TestCase):
    def render(self, name, theme="cyan"):
        return personality.render_interface({"name": name, "theme": theme})

    def test_escapes_markup_in_the_avatar_name(self):
        html = self.render("Nexus <script>alert(1)</script>")
        self.assertNotIn("<h1>Nexus <script>", html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html)

    def test_escapes_ampersands(self):
        self.assertIn("A &amp; B", self.render("A & B"))

    def test_applies_the_selected_theme(self):
        accent, glow = THEME_COLORS["violet"]
        html = self.render("Nexus", theme="violet")
        self.assertIn(accent, html)
        self.assertIn(glow, html)

    def test_contains_the_local_only_interface_copy(self):
        html = self.render("Nexus")
        self.assertIn("Mensagens são registradas neste dispositivo", html)
        self.assertIn('id="message-form"', html)

    def test_uses_the_same_themes_as_the_build_contract(self):
        self.assertEqual(set(personality.THEMES), {"cyan", "violet", "amber"})


if __name__ == "__main__":
    unittest.main()
