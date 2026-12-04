"""Single source of truth for the build-profile contract.

Shared by the interactive wizard (``ui.installer_wizard``), the build-time
validator (``nexu-builder/apply-profile.py``) and the avatar runtime
(``ai.avatar_core``) so all three always agree on the allowed packages,
themes and profile shape.
"""

from __future__ import annotations

import re

SCHEMA_VERSION = 1
ICON = "dragon-mage"

#: Profile presets offered by the installer wizard.
PROFILES: dict[str, tuple[str, ...]] = {
    "standard": ("nexus-server", "nexus-avatar"),
    "kali-defensive": ("lynis", "yara", "wireshark", "tcpdump", "clamav"),
    "jarvis": ("open-jarvis",),
    "goodeye": ("open-eye",),
}

#: Every package a build profile may request (union of the presets above).
ALLOWED_PACKAGES: frozenset[str] = frozenset(
    package for packages in PROFILES.values() for package in packages
)

#: Theme name -> (accent colour, glow colour) used by the avatar interface.
THEME_COLORS: dict[str, tuple[str, str]] = {
    "cyan": ("#55eeff", "#21d8ff88"),
    "violet": ("#c7a6ff", "#a976ff88"),
    "amber": ("#ffd166", "#ffb52e88"),
}

#: Supported theme names.
THEMES: frozenset[str] = frozenset(THEME_COLORS)

_FORBIDDEN_NAME_CHARS = re.compile(r"[\x00-\x1f<>]")


def validate_profile(profile: object) -> str | None:
    """Return the legacy error message when *profile* is not buildable, else None.

    The messages are the exact ones historically printed by
    ``apply-profile.py`` so build logs stay unchanged.
    """
    if not isinstance(profile, dict) or profile.get("schema_version") != SCHEMA_VERSION:
        return "Unsupported build profile schema."

    packages = profile.get("packages")
    theme = profile.get("theme")
    icon = profile.get("icon")
    personality = profile.get("personality")
    if (
        not isinstance(packages, list)
        or any(not isinstance(item, str) or item not in ALLOWED_PACKAGES for item in packages)
        or not isinstance(theme, str)
        or theme not in THEMES
        or not isinstance(icon, str)
        or icon != ICON
        or not isinstance(personality, dict)
    ):
        return "Build profile contains unsupported package or visual settings."

    name = personality.get("name")
    tone = personality.get("tone")
    if (
        not isinstance(name, str)
        or not 1 <= len(name) <= 64
        or _FORBIDDEN_NAME_CHARS.search(name)
        or not isinstance(tone, str)
        or not 1 <= len(tone) <= 128
        or _FORBIDDEN_NAME_CHARS.search(tone)
    ):
        return "Invalid avatar name or tone."
    return None
