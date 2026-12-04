"""A constrained bridge for launching administrator-approved Windows applications."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any


class HybridRuntimeError(RuntimeError):
    """Raised when a configured hybrid-runtime operation cannot be completed."""


def _is_wsl() -> bool:
    release = Path("/proc/sys/kernel/osrelease")
    try:
        return "microsoft" in release.read_text(encoding="utf-8").lower()
    except OSError:
        return False


def validate_app_name(app_name: str) -> None:
    """Reject empty or oversized application names."""
    if not app_name or len(app_name) > 64:
        raise HybridRuntimeError("Invalid application name.")


def load_allowlist(path: Path) -> dict[str, object]:
    """Read the trusted Win32 allowlist JSON object from *path*."""
    try:
        allowlist = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise HybridRuntimeError(f"Cannot read Win32 allowlist: {exc}") from exc
    if not isinstance(allowlist, dict):
        raise HybridRuntimeError("Win32 allowlist must be a JSON object.")
    return allowlist


def resolve_executable(app_name: str, allowlist: dict[str, object]) -> str:
    """Return the approved WSL path for *app_name* or raise."""
    executable = allowlist.get(app_name)
    if (
        not isinstance(executable, str)
        or not re.fullmatch(r"/mnt/[a-zA-Z]/[a-zA-Z0-9 _./()-]+\.exe", executable)
    ):
        raise HybridRuntimeError(f"Application is not approved: {app_name}")
    return executable


class HybridRuntime:
    """Expose Linux/WSL capabilities without accepting arbitrary command lines."""

    def __init__(self, allowlist_path: Path | None = None) -> None:
        self.allowlist_path = allowlist_path or Path(
            os.environ.get(
                "NEXUS_WIN32_ALLOWLIST",
                "/etc/nexus-os/win32-apps.json",
            )
        )

    def capabilities(self) -> dict[str, Any]:
        windows_interop = _is_wsl()
        return {
            "linux": True,
            "wsl": windows_interop,
            "windows_interop": bool(windows_interop and shutil.which("cmd.exe")),
        }

    def launch_windows_app(self, app_name: str) -> subprocess.Popen[bytes]:
        """Launch a named, preconfigured executable without arguments or a shell."""
        if not _is_wsl():
            raise HybridRuntimeError("Win32 interop is available only inside WSL.")
        if not shutil.which("cmd.exe"):
            raise HybridRuntimeError("WSL Win32 interop is unavailable or disabled.")
        validate_app_name(app_name)
        executable = resolve_executable(app_name, load_allowlist(self.allowlist_path))

        # A fixed executable and no caller-provided arguments prevent this bridge
        # from becoming a general-purpose command execution endpoint.
        return subprocess.Popen(
            [executable],
            shell=False,
            close_fds=True,
        )
