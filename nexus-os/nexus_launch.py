#!/usr/bin/env python3
"""Boot-time coordinator for the local Nexus services."""

from __future__ import annotations

import argparse
import shutil
import sys
import webbrowser
from collections.abc import Sequence

from core.service_coordinator import (
    HEALTH_ENDPOINTS,
    UI_URL,
    start_services,
    wait_for_endpoint,
)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-open", action="store_true", help="Do not open the local avatar UI.")
    args = parser.parse_args(argv)

    if shutil.which("systemctl") is None:
        print("systemctl is required to start Nexus services.", file=sys.stderr)
        return 1

    exit_code, error = start_services()
    if exit_code:
        print(error, file=sys.stderr)
        return exit_code

    if not args.no_open:
        for endpoint in HEALTH_ENDPOINTS:
            if not wait_for_endpoint(endpoint):
                print("NEXU-OS local services did not become healthy.", file=sys.stderr)
                return 1
        if not webbrowser.open(UI_URL):
            print(
                "Could not open a browser; visit http://127.0.0.1:8766/ manually.",
                file=sys.stderr,
            )
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
