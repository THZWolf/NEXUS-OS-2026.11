import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "nexus-os"))
from core.profile_schema import validate_profile
from ui import installer_wizard


class ResolvePackagesTests(unittest.TestCase):
    def test_expands_and_sorts_a_single_preset(self):
        self.assertEqual(
            installer_wizard.resolve_packages(["standard"]),
            ["nexus-avatar", "nexus-server"],
        )

    def test_merges_and_deduplicates_presets(self):
        self.assertEqual(
            installer_wizard.resolve_packages(["standard", "jarvis", "standard"]),
            ["nexus-avatar", "nexus-server", "open-jarvis"],
        )

    def test_strips_and_lowercases_entries(self):
        self.assertEqual(
            installer_wizard.resolve_packages(["  KALI-DEFENSIVE "]),
            ["clamav", "lynis", "tcpdump", "wireshark", "yara"],
        )

    def test_ignores_blank_entries(self):
        self.assertEqual(
            installer_wizard.resolve_packages(["", "  ", "goodeye"]),
            ["open-eye"],
        )

    def test_rejects_unknown_profile_with_legacy_message(self):
        with self.assertRaises(ValueError) as caught:
            installer_wizard.resolve_packages(["standard", "evil", "also-bad"])
        self.assertEqual(
            str(caught.exception),
            "Perfis desconhecidos: also-bad, evil",
        )


class MakeProfileTests(unittest.TestCase):
    def test_shape_satisfies_the_build_contract(self):
        profile = installer_wizard.make_profile(
            ["nexus-server"], "cyan", "Nexus", "objetivo"
        )
        self.assertIsNone(validate_profile(profile))

    def test_stamps_schema_version_and_defaults(self):
        profile = installer_wizard.make_profile(
            ["lynis"], "amber", "Nexus", "claro"
        )
        self.assertEqual(profile["schema_version"], 1)
        self.assertEqual(profile["icon"], "dragon-mage")
        self.assertEqual(profile["personality"]["language"], "pt-BR")
        self.assertEqual(profile["theme"], "amber")

    def test_every_preset_produces_a_valid_profile(self):
        for preset, packages in installer_wizard.PROFILES.items():
            with self.subTest(preset=preset):
                profile = installer_wizard.make_profile(
                    sorted(packages), "violet", "Nexus", "claro"
                )
                self.assertIsNone(validate_profile(profile))


if __name__ == "__main__":
    unittest.main()
