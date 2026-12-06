"""Comando ``nexus-doctor``: diagnóstico e reparo assistido do NEXUS OS."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

from . import diagnostics


def _is_root() -> bool:
    geteuid = getattr(os, "geteuid", None)
    return bool(geteuid and geteuid() == 0)


def _restart_services() -> None:
    for unit in ("nexus-avatar", "open-eye"):
        try:
            subprocess.run(
                ["systemctl", "restart", unit],
                check=False,
                timeout=30,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            print(f"nexus-doctor: não foi possível reiniciar {unit}: {exc}", file=sys.stderr)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="nexus-doctor",
        description="Verifica serviços, portas, RAM, disco e modelo do NEXUS OS.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="imprime o relatório completo em JSON",
    )
    parser.add_argument(
        "--fix",
        action="store_true",
        help="reinicia nexus-avatar e open-eye se houver falha (requer root)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    report = diagnostics.collect()

    if args.fix and report.get("status") != "ok":
        if not _is_root():
            print(
                "nexus-doctor: --fix requer root. Use: sudo nexus-doctor --fix",
                file=sys.stderr,
            )
            return 2
        print("nexus-doctor: reiniciando serviços...", file=sys.stderr)
        _restart_services()
        report = diagnostics.collect()

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(diagnostics.format_report(report))

    return 0 if report.get("status") == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
