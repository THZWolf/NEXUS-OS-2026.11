"""Behavioural tests for scripts/install-openjarvis.sh.

The script is run under a real POSIX shell with ``curl`` and ``jarvis``
replaced by stubs, so no network access or OpenJarvis installation happens.
"""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "install-openjarvis.sh"

CURL_STUB = """#!/bin/sh
out=""
prev=""
for arg in "$@"; do
  if [ "$prev" = "-o" ]; then out="$arg"; fi
  prev="$arg"
done
printf 'echo installer-ran\\n' > "$out"
: > "$(dirname "$0")/curl.called"
"""

JARVIS_STUB = """#!/bin/sh
printf '%s\\n' "$*" >> "$(dirname "$0")/jarvis.log"
"""


def find_bash():
    """Return a POSIX shell path, preferring Git for Windows over the WSL launcher.

    ``git.exe/bin/bash.exe`` rewrites PATH on startup (prepending /ucrt64/bin),
    which would shadow the stubs; ``usr/bin/bash.exe`` honours the inherited
    PATH, so it is tried first.
    """
    if os.name != "nt":
        return shutil.which("bash")
    git = shutil.which("git")
    if git:
        root = Path(git).resolve().parent.parent
        for candidate in (root / "usr" / "bin" / "bash.exe", root / "bin" / "bash.exe"):
            if candidate.exists():
                return str(candidate)
    return None


def tool_path(stub: Path) -> str:
    """PATH with the stubs first and just enough system tools for the script."""
    if os.name == "nt":
        git = Path(shutil.which("git")).resolve()
        tools = git.parent.parent / "usr" / "bin"
        entries = [str(stub), str(tools)]
    else:
        entries = [str(stub), "/usr/bin", "/bin"]
    return os.pathsep.join(entries)


BASH = find_bash()


@unittest.skipIf(BASH is None, "a POSIX shell (Git bash) is required")
class InstallOpenJarvisTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.stub = self.root / "stub"
        self.stub.mkdir()
        self.home = self.root / "home"
        self.home.mkdir()
        curl_stub = self.stub / "curl"
        curl_stub.write_text(CURL_STUB, encoding="utf-8")
        curl_stub.chmod(0o755)

    def tearDown(self):
        self.temporary.cleanup()

    def run_script(self, answer, with_jarvis=True):
        if with_jarvis:
            jarvis_stub = self.stub / "jarvis"
            jarvis_stub.write_text(JARVIS_STUB, encoding="utf-8")
            jarvis_stub.chmod(0o755)
        env = dict(os.environ)
        env["PATH"] = tool_path(self.stub)
        env["HOME"] = str(self.home)
        # Binary stdin: text mode would translate "\n" into "\r\n" on Windows,
        # and the script's `read -r` would then see a trailing carriage return.
        result = subprocess.run(
            [BASH, SCRIPT.name],
            cwd=SCRIPT.parent,
            input=answer.encode("utf-8"),
            capture_output=True,
            env=env,
            timeout=60,
        )
        result.stdout = result.stdout.decode("utf-8", errors="replace")
        result.stderr = result.stderr.decode("utf-8", errors="replace")
        return result

    def test_shows_banner_and_prompt(self):
        result = self.run_script("n\n")
        self.assertIn("OpenJarvis setup downloads", result.stdout)
        self.assertIn("Continue? [y/N]", result.stdout)

    def test_cancel_never_touches_the_network(self):
        result = self.run_script("n\n")
        self.assertEqual(result.returncode, 0)
        self.assertIn("Cancelled.", result.stdout)
        self.assertFalse((self.stub / "curl.called").exists())

    def test_confirm_downloads_and_initialises_the_preset(self):
        result = self.run_script("y\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.stub / "curl.called").exists())
        log = (self.stub / "jarvis.log").read_text(encoding="utf-8")
        self.assertEqual(log, "init --preset chat-simple\n")

    def test_accepts_yes_and_uppercase_variants(self):
        for answer in ("yes\n", "YES\n", "Y\n"):
            with self.subTest(answer=answer.strip()):
                result = self.run_script(answer)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertTrue((self.stub / "curl.called").exists())
                self.assertTrue((self.stub / "jarvis.log").exists())

    def test_fails_when_the_jarvis_command_is_unavailable(self):
        result = self.run_script("y\n", with_jarvis=False)
        self.assertEqual(result.returncode, 1)
        self.assertIn("jarvis command is unavailable", result.stderr)
        # The installer did run; only the final verification failed.
        self.assertTrue((self.stub / "curl.called").exists())


if __name__ == "__main__":
    unittest.main()
