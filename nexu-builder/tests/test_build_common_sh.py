"""Unit tests for nexu-builder/lib/build-common.sh (shared build helpers)."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
LIB = REPO / "nexu-builder" / "lib" / "build-common.sh"


def find_shell():
    """Return a POSIX shell path, preferring Git for Windows over the WSL launcher.

    git.exe/bin/bash.exe rewrites PATH on startup (prepending /ucrt64/bin),
    which would shadow test stubs; the MSYS binaries under usr/bin honour the
    inherited PATH.
    """
    if os.name != "nt":
        return shutil.which("sh") or shutil.which("bash")
    git = shutil.which("git")
    if git:
        root = Path(git).resolve().parent.parent
        for candidate in (root / "usr" / "bin" / "sh.exe", root / "usr" / "bin" / "bash.exe"):
            if candidate.exists():
                return str(candidate)
    return None


def system_path():
    """The real system tool directory (outside any stub directory)."""
    if os.name == "nt":
        git = shutil.which("git")
        if not git:
            return None
        return str(Path(git).resolve().parent.parent / "usr" / "bin")
    return "/usr/bin" + os.pathsep + "/bin"


SHELL = find_shell()
LIB_POSIX = str(LIB).replace("\\", "/")


@unittest.skipIf(SHELL is None or not LIB.exists(), "a POSIX shell and build-common.sh are required")
class BuildCommonLibTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.stub = self.root / "stub"
        self.stub.mkdir()
        self.case = 0

    def tearDown(self):
        self.temporary.cleanup()

    def write_stub(self, name, body):
        path = self.stub / name
        path.write_text("#!/bin/sh\n" + body.rstrip("\n") + "\n", encoding="utf-8", newline="\n")
        path.chmod(0o755)
        return path

    def run_lib(self, body, path=None):
        """Source the library and run *body* under the POSIX shell."""
        self.case += 1
        script = self.root / f"case-{self.case}.sh"
        script.write_text(f'. "{LIB_POSIX}"\n{body}\n', encoding="utf-8", newline="\n")
        env = dict(os.environ)
        if path is None:
            system = system_path()
            path = os.pathsep.join([str(self.stub)] + ([system] if system else []))
        env["PATH"] = path
        env["HOME"] = str(self.root)
        return subprocess.run(
            [SHELL, script.name],
            cwd=self.root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            timeout=30,
        )

    # -- file hygiene ------------------------------------------------------
    def test_library_passes_shell_syntax_check(self):
        result = subprocess.run([SHELL, "-n", LIB_POSIX], capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_sourcing_has_no_side_effects(self):
        result = self.run_lib("echo SOURCED-OK")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "SOURCED-OK\n")

    # -- nexus_require_root ------------------------------------------------
    def test_require_root_passes_for_root(self):
        self.write_stub("id", "printf '0\\n'")
        result = self.run_lib("nexus_require_root 'no root message' && echo ROOT-OK")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ROOT-OK", result.stdout)

    def test_require_root_fails_with_the_caller_message(self):
        self.write_stub("id", "printf '1000\\n'")
        message = "ISO build requires root: sudo sh ./nexu-builder/build-iso.sh [--configure]"
        result = self.run_lib(f"nexus_require_root '{message}' || echo rc=$?")
        self.assertEqual(result.stdout.strip(), "rc=1")
        self.assertEqual(result.stderr, message + "\n")

    # -- nexus_require_amd64 ----------------------------------------------
    def test_require_amd64_passes_for_amd64(self):
        self.write_stub("dpkg", "printf 'amd64\\n'")
        result = self.run_lib("nexus_require_amd64 'not amd64' && echo ARCH-OK")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ARCH-OK", result.stdout)

    def test_require_amd64_fails_for_other_architectures(self):
        self.write_stub("dpkg", "printf 'arm64\\n'")
        message = "Build the x86_64 ISO on a native amd64 Debian host."
        result = self.run_lib(f"nexus_require_amd64 '{message}' || echo rc=$?")
        self.assertEqual(result.stdout.strip(), "rc=1")
        self.assertEqual(result.stderr, message + "\n")

    # -- nexus_require_commands -------------------------------------------
    def test_require_commands_accepts_resolvable_commands(self):
        result = self.run_lib(
            "nexus_require_commands sh grep && echo CMD-OK; "
            "echo \"missing=[$NEXUS_MISSING_COMMAND]\""
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("CMD-OK", result.stdout)
        self.assertIn("missing=[]", result.stdout)

    def test_require_commands_reports_the_first_missing_command(self):
        result = self.run_lib(
            "nexus_require_commands sh no-such-tool-xyz || echo \"rc=$? missing=$NEXUS_MISSING_COMMAND\""
        )
        self.assertEqual(result.stdout.strip(), "rc=1 missing=no-such-tool-xyz")
        self.assertEqual(result.stderr, "Missing required command: no-such-tool-xyz\n")

    # -- version helpers ---------------------------------------------------
    def test_validate_version_accepts_only_yyyy_mm(self):
        result = self.run_lib(
            "\n".join(
                [
                    "nexus_validate_version 2026.11 || echo 'FAIL accepted-missing'",
                    "nexus_validate_version 2026.1 && echo 'FAIL 2026.1'",
                    "nexus_validate_version 2026-11 && echo 'FAIL 2026-11'",
                    "nexus_validate_version v2026.11 && echo 'FAIL v2026.11'",
                    "nexus_validate_version 2026.111 && echo 'FAIL 2026.111'",
                    "nexus_validate_version '' && echo 'FAIL empty'",
                    "echo DONE",
                ]
            )
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "DONE\n")

    def test_release_iso_name_matches_the_artifact_convention(self):
        result = self.run_lib("nexus_release_iso_name 2026.11")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "NexusDesktopOS-Security-2026.11-amd64.hybrid.iso\n")

    # -- squashfs verification --------------------------------------------
    def test_verify_squashfs_metadata_accepts_zstd_at_one_mib(self):
        result = self.run_lib(
            "nexus_verify_squashfs_metadata 'Compression: zstd (level 19)\n"
            "Block size                 1048576' && echo VERIFY-OK"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("VERIFY-OK", result.stdout)

    def test_verify_squashfs_metadata_rejects_other_compression(self):
        result = self.run_lib(
            "nexus_verify_squashfs_metadata 'Compression: gzip\n"
            "Block size                 1048576' || echo rc=$?"
        )
        self.assertEqual(result.stdout.strip(), "rc=1")
        self.assertIn("RootFS does not use zstd compression.", result.stderr)

    def test_verify_squashfs_metadata_rejects_wrong_block_size(self):
        result = self.run_lib(
            "nexus_verify_squashfs_metadata 'Compression: zstd\n"
            "Block size                 524288' || echo rc=$?"
        )
        self.assertEqual(result.stdout.strip(), "rc=1")
        self.assertIn("RootFS block size is not 1 MiB.", result.stderr)


if __name__ == "__main__":
    unittest.main()
