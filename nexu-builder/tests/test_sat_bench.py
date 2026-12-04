"""Tests for Saturn benchmark port binding and fallback."""

from __future__ import annotations

import errno
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import sat_bench


class SatBenchPortTests(unittest.TestCase):
    def test_bind_server_falls_back_when_default_port_is_busy(self) -> None:
        for busy_errno in (errno.EADDRINUSE, 10048, 10013):
            with self.subTest(busy_errno=busy_errno):
                calls: list[tuple[str, int]] = []
                sentinel = object()

                def factory(addr, _handler):
                    calls.append(addr)
                    if addr[1] == sat_bench.DEFAULT_PORT:
                        raise OSError(busy_errno, "address in use")
                    return sentinel

                with mock.patch.dict(os.environ, {}, clear=False):
                    os.environ.pop("SATURN_PORT", None)
                    server, bound_port = sat_bench.bind_server(server_factory=factory)

                self.assertIs(server, sentinel)
                self.assertEqual(bound_port, sat_bench.FALLBACK_PORT)
                self.assertEqual(
                    calls,
                    [("127.0.0.1", sat_bench.DEFAULT_PORT), ("127.0.0.1", sat_bench.FALLBACK_PORT)],
                )

    def test_bind_server_does_not_fallback_when_port_is_explicit(self) -> None:
        def factory(_addr, _handler):
            raise OSError(errno.EADDRINUSE, "address in use")

        with mock.patch.dict(os.environ, {"SATURN_PORT": "8765"}, clear=False):
            with self.assertRaises(OSError):
                sat_bench.bind_server(server_factory=factory)


if __name__ == "__main__":
    unittest.main()
