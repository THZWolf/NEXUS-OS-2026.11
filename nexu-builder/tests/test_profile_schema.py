import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "nexus-os"))
from core import profile_schema


def valid_profile(**overrides):
    profile = {
        "schema_version": 1,
        "packages": ["nexus-server", "lynis"],
        "theme": "violet",
        "icon": "dragon-mage",
        "personality": {"name": "Nexus", "tone": "claro, respeitoso e objetivo"},
    }
    profile.update(overrides)
    return profile


class ProfileSchemaTests(unittest.TestCase):
    def test_accepts_a_well_formed_profile(self):
        self.assertIsNone(profile_schema.validate_profile(valid_profile()))

    def test_constants_match_the_documented_contract(self):
        self.assertEqual(profile_schema.SCHEMA_VERSION, 1)
        self.assertEqual(profile_schema.ICON, "dragon-mage")
        self.assertEqual(profile_schema.THEMES, {"cyan", "violet", "amber"})

    def test_presets_only_offer_allowed_packages(self):
        for preset in profile_schema.PROFILES.values():
            self.assertTrue(
                set(preset) <= profile_schema.ALLOWED_PACKAGES,
                set(preset) - profile_schema.ALLOWED_PACKAGES,
            )

    def test_allowed_packages_equals_union_of_presets(self):
        union = {
            package
            for packages in profile_schema.PROFILES.values()
            for package in packages
        }
        self.assertEqual(profile_schema.ALLOWED_PACKAGES, union)

    def test_allowed_packages_matches_the_legacy_allowlist(self):
        # The exact set historically hard-coded in apply-profile.py.
        self.assertEqual(
            profile_schema.ALLOWED_PACKAGES,
            {
                "nexus-server",
                "nexus-avatar",
                "lynis",
                "yara",
                "wireshark",
                "tcpdump",
                "clamav",
                "open-jarvis",
                "open-eye",
            },
        )

    def test_theme_colors_cover_every_theme(self):
        self.assertEqual(set(profile_schema.THEMES), set(profile_schema.THEME_COLORS))
        for accent, glow in profile_schema.THEME_COLORS.values():
            self.assertTrue(accent.startswith("#"))
            self.assertTrue(glow.startswith("#"))

    def test_rejects_non_mapping_profile(self):
        self.assertEqual(
            profile_schema.validate_profile(["not", "a", "profile"]),
            "Unsupported build profile schema.",
        )

    def test_rejects_wrong_schema_version(self):
        self.assertEqual(
            profile_schema.validate_profile(valid_profile(schema_version=2)),
            "Unsupported build profile schema.",
        )

    def test_rejects_unknown_package(self):
        self.assertEqual(
            profile_schema.validate_profile(valid_profile(packages=["nmap"])),
            "Build profile contains unsupported package or visual settings.",
        )

    def test_rejects_non_string_package(self):
        self.assertEqual(
            profile_schema.validate_profile(valid_profile(packages=["lynis", 7])),
            "Build profile contains unsupported package or visual settings.",
        )

    def test_rejects_unknown_theme(self):
        self.assertEqual(
            profile_schema.validate_profile(valid_profile(theme="neon")),
            "Build profile contains unsupported package or visual settings.",
        )

    def test_rejects_wrong_icon(self):
        self.assertEqual(
            profile_schema.validate_profile(valid_profile(icon="other-icon")),
            "Build profile contains unsupported package or visual settings.",
        )

    def test_rejects_missing_personality(self):
        profile = valid_profile()
        del profile["personality"]
        self.assertEqual(
            profile_schema.validate_profile(profile),
            "Build profile contains unsupported package or visual settings.",
        )

    def test_rejects_markup_in_avatar_name(self):
        profile = valid_profile(personality={"name": "Nexus<evil>", "tone": "ok"})
        self.assertEqual(
            profile_schema.validate_profile(profile),
            "Invalid avatar name or tone.",
        )

    def test_rejects_control_characters_in_name(self):
        profile = valid_profile(personality={"name": "Nex\u0000us", "tone": "ok"})
        self.assertEqual(
            profile_schema.validate_profile(profile),
            "Invalid avatar name or tone.",
        )

    def test_rejects_empty_and_oversized_name(self):
        for name in ("", "x" * 65):
            with self.subTest(name=name):
                profile = valid_profile(personality={"name": name, "tone": "ok"})
                self.assertEqual(
                    profile_schema.validate_profile(profile),
                    "Invalid avatar name or tone.",
                )

    def test_rejects_bad_tone(self):
        for tone in ("", "t" * 129, "line\nbreak"):
            with self.subTest(tone=tone):
                profile = valid_profile(personality={"name": "Nexus", "tone": tone})
                self.assertEqual(
                    profile_schema.validate_profile(profile),
                    "Invalid avatar name or tone.",
                )


if __name__ == "__main__":
    unittest.main()
