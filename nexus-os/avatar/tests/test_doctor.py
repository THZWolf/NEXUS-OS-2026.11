from __future__ import annotations

import contextlib
import io
import json
import unittest
from unittest import mock

from nexus_avatar import doctor

REPORT = {
    "status": "ok",
    "ts": "2026-12-04T12:00:00-03:00",
    "version": "2026.11",
    "checks": [
        {
            "id": "ram",
            "label": "Memória RAM",
            "ok": True,
            "detail": "ok",
            "hint": "",
            "required": True,
        }
    ],
    "summary": "Diagnóstico NEXUS: tudo certo.",
}


class DoctorTests(unittest.TestCase):
    def test_json_output_and_exit_code(self) -> None:
        output = io.StringIO()
        with mock.patch.object(doctor.diagnostics, "collect", return_value=dict(REPORT)), contextlib.redirect_stdout(output):
            code = doctor.main(["--json"])
        self.assertEqual(code, 0)
        parsed = json.loads(output.getvalue())
        self.assertEqual(parsed["status"], "ok")
        self.assertEqual(parsed["version"], "2026.11")

    def test_failure_exit_code(self) -> None:
        failed = dict(REPORT, status="fail", summary="Falha")
        output = io.StringIO()
        with mock.patch.object(doctor.diagnostics, "collect", return_value=failed), contextlib.redirect_stdout(output):
            code = doctor.main([])
        self.assertEqual(code, 1)
        self.assertIn("STATUS: FAIL", output.getvalue())


if __name__ == "__main__":
    unittest.main()
