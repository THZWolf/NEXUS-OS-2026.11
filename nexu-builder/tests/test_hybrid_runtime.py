import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "nexus-os"))
from core import hybrid_runtime
from core.hybrid_runtime import (
    HybridRuntime,
    HybridRuntimeError,
    load_allowlist,
    resolve_executable,
    validate_app_name,
)


class AppNameTests(unittest.TestCase):
    def test_accepts_a_normal_name(self):
        validate_app_name("editor")

    def test_rejects_empty_and_oversized_names(self):
        for name in ("", "x" * 65):
            with self.subTest(length=len(name)):
                with self.assertRaisesRegex(
                    HybridRuntimeError, "Invalid application name"
                ):
                    validate_app_name(name)


class AllowlistTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)

    def tearDown(self):
        self.temporary.cleanup()

    def write(self, content):
        path = self.root / "win32-apps.json"
        path.write_text(content, encoding="utf-8")
        return path

    def test_loads_json_object(self):
        path = self.write(json.dumps({"editor": "/mnt/c/Tools/editor.exe"}))
        self.assertEqual(load_allowlist(path), {"editor": "/mnt/c/Tools/editor.exe"})

    def test_rejects_missing_file(self):
        with self.assertRaisesRegex(HybridRuntimeError, "Cannot read Win32 allowlist"):
            load_allowlist(self.root / "absent.json")

    def test_rejects_invalid_json(self):
        path = self.write("{not json")
        with self.assertRaisesRegex(HybridRuntimeError, "Cannot read Win32 allowlist"):
            load_allowlist(path)

    def test_rejects_non_object_json(self):
        path = self.write('["/mnt/c/x.exe"]')
        with self.assertRaisesRegex(
            HybridRuntimeError, "Win32 allowlist must be a JSON object"
        ):
            load_allowlist(path)


class ResolveExecutableTests(unittest.TestCase):
    def test_returns_approved_executable(self):
        allowlist = {"editor": "/mnt/c/Tools/editor.exe"}
        self.assertEqual(
            resolve_executable("editor", allowlist), "/mnt/c/Tools/editor.exe"
        )

    def test_rejects_unknown_application(self):
        with self.assertRaisesRegex(
            HybridRuntimeError, "Application is not approved: ghost"
        ):
            resolve_executable("ghost", {"editor": "/mnt/c/e.exe"})

    def test_rejects_non_approved_paths(self):
        rejected = [
            "C:/Windows/notepad.exe",
            "/mnt/c/tool.bat",
            "/mnt/tool.exe",
            "/mnt/c/evil;rm.exe",
            "/mnt/c/app.exe --flag",
        ]
        for executable in rejected:
            with self.subTest(executable=executable):
                with self.assertRaises(HybridRuntimeError):
                    resolve_executable("editor", {"editor": executable})

    def test_rejects_non_string_values(self):
        with self.assertRaises(HybridRuntimeError):
            resolve_executable("editor", {"editor": 42})


class HybridRuntimeTests(unittest.TestCase):
    def test_capabilities_always_report_linux(self):
        capabilities = HybridRuntime().capabilities()
        self.assertIs(capabilities["linux"], True)
        self.assertIsInstance(capabilities["wsl"], bool)
        self.assertIsInstance(capabilities["windows_interop"], bool)

    @unittest.skipIf(hybrid_runtime._is_wsl(), "launch path requires a non-WSL host")
    def test_launch_is_rejected_outside_wsl(self):
        with self.assertRaisesRegex(HybridRuntimeError, "only inside WSL"):
            HybridRuntime().launch_windows_app("editor")


if __name__ == "__main__":
    unittest.main()
