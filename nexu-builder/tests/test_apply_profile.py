import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "apply-profile.py"
SPEC = importlib.util.spec_from_file_location("apply_profile", SCRIPT)
apply_profile = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(apply_profile)


class ApplyProfileTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.profile = self.root / "profile.json"
        self.destination = self.root / "etc" / "nexus-os"

    def tearDown(self):
        self.temporary.cleanup()

    def write_profile(self, **overrides):
        profile = {
            "schema_version": 1,
            "packages": ["nexus-server", "lynis"],
            "theme": "violet",
            "icon": "dragon-mage",
            "personality": {"name": "Nexus Test", "tone": "objetivo"},
        }
        profile.update(overrides)
        self.profile.write_text(json.dumps(profile), encoding="utf-8")

    def test_writes_personality_and_selected_profile(self):
        self.write_profile()
        self.assertEqual(
            apply_profile.apply_profile(self.profile, self.destination),
            0,
        )
        stored = json.loads((self.destination / "personality.json").read_text(encoding="utf-8"))
        self.assertEqual(stored["name"], "Nexus Test")
        self.assertEqual(stored["theme"], "violet")

    def test_rejects_unsupported_package(self):
        self.write_profile(packages=["unreviewed-package"])
        self.assertNotEqual(apply_profile.apply_profile(self.profile, self.destination), 0)
        self.assertFalse(self.destination.exists())

    def test_rejects_wrong_schema_version(self):
        self.write_profile(schema_version=2)
        self.assertNotEqual(apply_profile.apply_profile(self.profile, self.destination), 0)
        self.assertFalse(self.destination.exists())

    def test_rejects_unreadable_profile(self):
        self.profile.write_text("{not json", encoding="utf-8")
        self.assertNotEqual(apply_profile.apply_profile(self.profile, self.destination), 0)
        self.assertFalse(self.destination.exists())

    def test_rejects_markup_in_personality_name(self):
        self.write_profile(personality={"name": "Bad<Name>", "tone": "ok"})
        self.assertNotEqual(apply_profile.apply_profile(self.profile, self.destination), 0)
        self.assertFalse(self.destination.exists())

    def test_main_requires_exactly_two_arguments(self):
        original_argv = sys.argv
        try:
            sys.argv = ["apply-profile.py"]
            self.assertEqual(apply_profile.main(), 2)
        finally:
            sys.argv = original_argv


if __name__ == "__main__":
    unittest.main()
