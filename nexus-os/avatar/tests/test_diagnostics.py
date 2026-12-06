from __future__ import annotations

import unittest
from unittest import mock

from nexus_avatar import diagnostics

FAKE_STATUS = {
    "status": "ok",
    "time": "2026-12-04T12:00:00-03:00",
    "uptime_s": 3600,
    "ram_total_mb": 1980,
    "ram_available_mb": 980,
    "ram_used_mb": 1000,
    "cpu_count": 2,
    "load_1": 0.1,
    "disk_total_gb": 16.0,
    "disk_used_gb": 10.0,
    "disk_free_gb": 6.0,
    "disk_percent": 63,
    "ollama": True,
    "globe": True,
    "model": "qwen2.5:0.5b",
    "loaded_model": None,
    "loaded_size_mb": 0,
}


class DiagnosticsTests(unittest.TestCase):
    def _collect_ok(self) -> dict:
        with mock.patch.object(
            diagnostics.status, "system_status", return_value=dict(FAKE_STATUS)
        ), mock.patch.object(diagnostics, "_service_state", return_value=True), mock.patch.object(
            diagnostics, "_port_open", return_value=True
        ), mock.patch.object(
            diagnostics, "_model_present", return_value=True
        ), mock.patch.object(
            diagnostics, "_assets_present", return_value=True
        ), mock.patch.object(
            diagnostics, "_dashboard_present", return_value=True
        ), mock.patch.object(
            diagnostics, "_data_dir_writable", return_value=True
        ):
            return diagnostics.collect()

    def test_all_checks_ok(self) -> None:
        report = self._collect_ok()
        self.assertEqual(report["status"], "ok")
        self.assertEqual(len(report["checks"]), 9)
        self.assertIn("tudo certo", report["summary"])
        self.assertTrue(all(check["ok"] for check in report["checks"]))

    def test_failure_is_reported_with_hint(self) -> None:
        with mock.patch.object(
            diagnostics.status, "system_status", return_value=dict(FAKE_STATUS)
        ), mock.patch.object(diagnostics, "_service_state", return_value=True), mock.patch.object(
            diagnostics, "_port_open", side_effect=[True, False]
        ), mock.patch.object(
            diagnostics, "_model_present", return_value=True
        ), mock.patch.object(
            diagnostics, "_assets_present", return_value=True
        ), mock.patch.object(
            diagnostics, "_dashboard_present", return_value=True
        ), mock.patch.object(
            diagnostics, "_data_dir_writable", return_value=True
        ):
            report = diagnostics.collect()

        self.assertEqual(report["status"], "fail")
        self.assertIn("God's Eye", report["summary"])
        globe = next(check for check in report["checks"] if check["id"] == "open-eye")
        self.assertFalse(globe["ok"])
        self.assertIn("systemctl restart open-eye", globe["hint"])

    def test_format_report_marks_failures(self) -> None:
        report = self._collect_ok()
        text = diagnostics.format_report(report)
        self.assertIn("STATUS: OK", text)
        self.assertIn("[OK] Memória RAM", text)

    def test_low_memory_fails(self) -> None:
        low = dict(FAKE_STATUS, ram_available_mb=20)
        with mock.patch.object(
            diagnostics.status, "system_status", return_value=low
        ), mock.patch.object(diagnostics, "_service_state", return_value=True), mock.patch.object(
            diagnostics, "_port_open", return_value=True
        ), mock.patch.object(
            diagnostics, "_model_present", return_value=True
        ), mock.patch.object(
            diagnostics, "_assets_present", return_value=True
        ), mock.patch.object(
            diagnostics, "_dashboard_present", return_value=True
        ), mock.patch.object(
            diagnostics, "_data_dir_writable", return_value=True
        ):
            report = diagnostics.collect()
        self.assertEqual(report["status"], "fail")
        self.assertIn("Memória RAM", report["summary"])


if __name__ == "__main__":
    unittest.main()
