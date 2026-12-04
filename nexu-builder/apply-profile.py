#!/usr/bin/env python3
"""Validate a locally authored installer profile and write its runtime settings."""

from __future__ import annotations

import json
import sys
from pathlib import Path

# The profile contract lives with the payload it configures (nexus-os).
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "nexus-os"))

from core.profile_schema import validate_profile  # noqa: E402


def apply_profile(profile_path: Path, destination: Path) -> int:
    try:
        profile = json.loads(profile_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Invalid build profile: {exc}", file=sys.stderr)
        return 1
    error = validate_profile(profile)
    if error is not None:
        print(error, file=sys.stderr)
        return 1

    personality = profile["personality"]
    name = personality["name"]
    tone = personality["tone"]
    theme = profile["theme"]
    icon = profile["icon"]

    destination.mkdir(parents=True, exist_ok=True)
    runtime = {
        "name": name,
        "language": "pt-BR",
        "tone": tone,
        "theme": theme,
        "icon": icon,
        "avatar": {"enabled": True, "motion": "subtle"},
    }
    (destination / "personality.json").write_text(
        json.dumps(runtime, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (destination / "build-profile.json").write_text(
        json.dumps(profile, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return 0


def main() -> int:
    if len(sys.argv) != 3:
        print("Usage: apply-profile.py PROFILE.json DESTINATION_DIR", file=sys.stderr)
        return 2
    return apply_profile(Path(sys.argv[1]), Path(sys.argv[2]))


if __name__ == "__main__":
    raise SystemExit(main())
