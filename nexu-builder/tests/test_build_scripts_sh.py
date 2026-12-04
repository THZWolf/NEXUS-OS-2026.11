"""Behavioural tests for the Nexus OS build scripts.

A full ISO build needs root, live-build, network access and hours of time,
so these tests stub the external commands and exercise the early-exit guards
instead: argument handling, root/architecture requirements, missing-tool
messages and the QEMU boot-check helpers.
"""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]

# Functional stubs for tools the scripts call before any guard can fail.
DIRNAME_STUB = """#!/bin/sh
case "$1" in
  */*) printf '%s\\n' "${1%/*}" ;;
  *) printf '%s\\n' '.' ;;
esac
"""

BASENAME_STUB = """#!/bin/sh
printf '%s\\n' "${1##*/}"
"""


def find_shell():
    """POSIX shell path; prefer Git's usr/bin (bin/bash.exe rewrites PATH)."""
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
    if os.name == "nt":
        git = shutil.which("git")
        if not git:
            return None
        return str(Path(git).resolve().parent.parent / "usr" / "bin")
    return "/usr/bin" + os.pathsep + "/bin"


SHELL = find_shell()


def posix(path):
    """A path form the MSYS/POSIX shell accepts as a filesystem argument."""
    return str(path).replace("\\", "/")


class ScriptTestCase(unittest.TestCase):
    script = None  # set by subclasses

    def setUp(self):
        if SHELL is None:
            raise unittest.SkipTest("a POSIX shell is required")
        if self.script is None or not self.script.exists():
            raise unittest.SkipTest(f"script not present: {self.script}")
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

    def write_placeholder_stubs(self, *names):
        for name in names:
            self.write_stub(name, "exit 0")

    def run_script(self, args=(), path=None, env_extra=None, stub_dir=True):
        """Run the script under the POSIX shell.

        *path* defaults to stubs first, then the real system tools; pass the
        stub directory alone to force commands to be reported as missing.
        """
        self.case += 1
        if path is None:
            system = system_path()
            entries = ([str(self.stub)] if stub_dir else []) + ([system] if system else [])
            path = os.pathsep.join(entries)
        env = dict(os.environ)
        env["PATH"] = path
        env["HOME"] = str(self.root)
        if env_extra:
            env.update(env_extra)
        return subprocess.run(
            [SHELL, self.script.name, *[str(a) for a in args]],
            cwd=str(self.script.parent),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            timeout=60,
        )


class BuildIsoScriptTests(ScriptTestCase):
    """nexu-builder/build-iso.sh -- guards, in the order the script checks them."""

    script = REPO / "nexu-builder" / "build-iso.sh"

    def stubs_root_arch(self, arch="amd64"):
        self.write_stub("dirname", DIRNAME_STUB)
        self.write_stub("id", "printf '0\\n'")
        self.write_stub("dpkg", f"printf '{arch}\\n'")

    def test_requires_root(self):
        self.write_stub("dirname", DIRNAME_STUB)
        self.write_stub("id", "printf '1000\\n'")
        result = self.run_script(path=str(self.stub))
        self.assertEqual(result.returncode, 1)
        self.assertIn("ISO build requires root: sudo sh ./nexu-builder/build-iso.sh", result.stderr)

    def test_requires_amd64_host(self):
        self.stubs_root_arch("arm64")
        result = self.run_script(path=str(self.stub))
        self.assertEqual(result.returncode, 1)
        self.assertIn("Build the x86_64 ISO on a native amd64 Debian host.", result.stderr)

    def test_rejects_unknown_arguments(self):
        self.stubs_root_arch("amd64")
        result = self.run_script(args=["--bogus"], path=str(self.stub))
        self.assertEqual(result.returncode, 2)
        self.assertIn("Usage: build-iso.sh [--configure]", result.stderr)

    def test_reports_the_first_missing_build_command(self):
        self.stubs_root_arch("amd64")
        result = self.run_script(path=str(self.stub))
        self.assertEqual(result.returncode, 1)
        self.assertIn("Missing required command: lb", result.stderr)


class LiveBuildAutoConfigTests(ScriptTestCase):
    """iso/auto/config -- use Debian mirrors even on Ubuntu runners."""

    script = REPO / "iso" / "auto" / "config"

    def test_selects_debian_mode_and_mirrors(self):
        args_file = self.root / "lb-args.txt"
        self.write_stub("lb", 'printf "%s\\n" "$@" > "$LB_ARGS_FILE"')
        result = self.run_script(env_extra={"LB_ARGS_FILE": posix(args_file)})
        self.assertEqual(result.returncode, 0, result.stderr)
        args = args_file.read_text(encoding="utf-8").splitlines()
        self.assertIn("--ignore-system-defaults", args)
        self.assertIn("--build-with-chroot", args)
        self.assertEqual(args[args.index("--build-with-chroot") + 1], "false")
        self.assertEqual(args[args.index("--mode") + 1], "debian")
        for option, mirror in (
            ("--mirror-bootstrap", "https://deb.debian.org/debian/"),
            ("--mirror-chroot", "https://deb.debian.org/debian/"),
            ("--mirror-binary", "https://deb.debian.org/debian/"),
        ):
            self.assertEqual(args[args.index(option) + 1], mirror)
        self.assertEqual(args[args.index("--security") + 1], "false")
        self.assertEqual(args[args.index("--firmware-chroot") + 1], "false")
        self.assertEqual(args[args.index("--firmware-binary") + 1], "false")
        security_source = (
            "deb https://security.debian.org/debian-security bookworm-security "
            "main contrib non-free non-free-firmware"
        )
        for stage in ("chroot", "binary"):
            source_file = REPO / "iso" / "config" / "archives" / f"debian-security.list.{stage}"
            self.assertEqual(source_file.read_text(encoding="utf-8").strip(), security_source)
            backports_file = REPO / "iso" / "config" / "archives" / f"debian-backports.list.{stage}"
            self.assertEqual(
                backports_file.read_text(encoding="utf-8").strip(),
                "deb http://deb.debian.org/debian bookworm-backports main",
            )


class MksquashfsWrapperTests(ScriptTestCase):
    """nexu-builder/bin/mksquashfs -- enforce live filesystem settings."""

    script = REPO / "nexu-builder" / "bin" / "mksquashfs"

    def setUp(self):
        super().setUp()
        self.args_file = self.root / "mksquashfs-args.txt"
        self.real_mksquashfs = self.write_stub(
            "real-mksquashfs",
            'printf "%s\\n" "$@" > "$NEXU_ARGS_FILE"',
        )

    def run_wrapper(self, args):
        return self.run_script(
            args=args,
            path=str(self.stub),
            env_extra={
                "NEXU_REAL_MKSQUASHFS": posix(self.real_mksquashfs),
                "NEXU_ARGS_FILE": posix(self.args_file),
            },
        )

    def test_enforces_zstd_level_and_block_size(self):
        result = self.run_wrapper(["-noappend", "rootfs.squashfs", "rootfs"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.args_file.read_text(encoding="utf-8").splitlines(),
            [
                "-noappend",
                "rootfs.squashfs",
                "rootfs",
                "-comp",
                "zstd",
                "-Xcompression-level",
                "19",
                "-b",
                "1M",
            ],
        )

    def test_replaces_conflicting_live_build_compression_options(self):
        result = self.run_wrapper([
            "-comp", "xz",
            "-Xcompression-level", "7",
            "-b", "128K",
            "-noappend", "rootfs.squashfs", "rootfs",
        ])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.args_file.read_text(encoding="utf-8").splitlines(),
            [
                "-noappend",
                "rootfs.squashfs",
                "rootfs",
                "-comp",
                "zstd",
                "-Xcompression-level",
                "19",
                "-b",
                "1M",
            ],
        )

    def test_help_options_are_passed_through_unchanged(self):
        result = self.run_wrapper(["-version"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.args_file.read_text(encoding="utf-8").splitlines(), ["-version"])


class OpenJarvisChatScriptTests(ScriptTestCase):
    """overlay/usr/local/bin/nexus-openjarvis-chat -- launch the local chat."""

    script = REPO / "nexu-builder" / "overlay" / "usr" / "local" / "bin" / "nexus-openjarvis-chat"

    def test_runs_jarvis_when_installed(self):
        self.write_stub("jarvis", 'printf "OpenJarvis started\\n"')
        result = self.run_script(path=str(self.stub))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "OpenJarvis started")

    def test_reports_missing_jarvis_installation(self):
        result = self.run_script(path=str(self.stub))
        self.assertEqual(result.returncode, 1)
        self.assertIn("OpenJarvis is not installed.", result.stderr)


class IsoBuildScriptTests(ScriptTestCase):
    """iso/build.sh -- guards, including the dependency hint."""

    script = REPO / "iso" / "build.sh"

    def test_wrapped_build_uses_wrapper_without_preparing_chroot(self):
        source = self.script.read_text(encoding="utf-8")
        wrapped_setup = source.split(
            'if [ "${NEXU_BUILD_WRAPPED:-0}" = "1" ]; then', 1
        )[1].split("\nfi", 1)[0]

        self.assertIn('PATH="$PROJECT_ROOT/nexu-builder/bin:$PATH"', wrapped_setup)
        self.assertNotIn("lb bootstrap", wrapped_setup)
        self.assertNotIn("lb chroot", wrapped_setup)

    def test_requires_root(self):
        self.write_stub("dirname", DIRNAME_STUB)
        self.write_stub("id", "printf '1000\\n'")
        result = self.run_script(path=str(self.stub))
        self.assertEqual(result.returncode, 1)
        self.assertIn("This build needs root privileges: sudo sh ./build.sh", result.stderr)

    def test_missing_command_prints_the_dependency_hint(self):
        self.write_stub("dirname", DIRNAME_STUB)
        self.write_stub("id", "printf '0\\n'")
        result = self.run_script(path=str(self.stub))
        self.assertEqual(result.returncode, 1)
        self.assertIn("Missing required command: lb", result.stderr)
        self.assertIn("See README.md for Debian live-build dependencies.", result.stderr)

    def test_requires_amd64_host(self):
        self.write_stub("dirname", DIRNAME_STUB)
        self.write_stub("id", "printf '0\\n'")
        self.write_placeholder_stubs(
            "lb", "grep-aptavail", "debootstrap", "sha256sum", "find", "install", "chmod",
            "git", "node", "npm", "cp", "perl",
        )
        self.write_stub("dpkg", "printf 'arm64\\n'")
        result = self.run_script(path=str(self.stub))
        self.assertEqual(result.returncode, 1)
        self.assertIn("Build this x86_64 ISO on an amd64 Debian host", result.stderr)


class NetInstScriptTests(ScriptTestCase):
    """iso/build-netinst.sh -- no root needed, so the guards are easy to hit."""

    script = REPO / "iso" / "build-netinst.sh"

    def test_missing_xorriso_is_reported(self):
        self.write_stub("dirname", DIRNAME_STUB)
        result = self.run_script(path=str(self.stub))
        self.assertEqual(result.returncode, 1)
        self.assertIn("Missing required command: xorriso", result.stderr)

    def test_missing_base_iso_is_reported(self):
        self.write_placeholder_stubs("xorriso", "node", "npm")
        missing = self.root / "absent-base.iso"
        result = self.run_script(env_extra={"BASE_ISO": posix(missing)})
        self.assertEqual(result.returncode, 1)
        self.assertIn("Base installer ISO not found:", result.stderr)

    def test_base_iso_sha512_mismatch_is_rejected(self):
        self.write_placeholder_stubs("xorriso", "node", "npm")
        fake_base = self.root / "fake-base.iso"
        fake_base.write_bytes(b"not the approved Debian image")
        result = self.run_script(env_extra={"BASE_ISO": posix(fake_base)})
        self.assertEqual(result.returncode, 1)
        self.assertIn("Base ISO SHA-512 does not match the approved Debian 13.7 image.", result.stderr)


QEMU_STUB = """#!/bin/sh
log=""
prev=""
for arg in "$@"; do
  if [ "$prev" = "-serial" ]; then log="${arg#file:}"; fi
  prev="$arg"
done
if [ -n "$log" ]; then
  printf '%s\\n' "${QEMU_LOG_TEXT-NEXU_STATUS: boot}" > "$log"
fi
exit "${QEMU_EXIT:-0}"
"""

QEMU_ARGV_STUB = """#!/bin/sh
printf '%s\\n' "$@" > "$QEMU_ARGV_FILE"
exit 0
"""


class IsoBootHeadlessTests(ScriptTestCase):
    """nexu-builder/test-iso-headless.sh -- serial-log boot verification."""

    script = REPO / "nexu-builder" / "test-iso-headless.sh"

    def setUp(self):
        super().setUp()
        self.iso = self.root / "NexusTest.iso"
        self.iso.write_bytes(b"fake iso")

    def test_requires_exactly_one_existing_iso(self):
        result = self.run_script(args=(), path=str(self.stub))
        self.assertEqual(result.returncode, 2)
        self.assertIn("Usage: test-iso-headless.sh PATH_TO_ISO", result.stderr)

    def test_missing_iso_file_is_a_usage_error(self):
        result = self.run_script(args=[posix(self.root / "absent.iso")], path=str(self.stub))
        self.assertEqual(result.returncode, 2)
        self.assertIn("Usage: test-iso-headless.sh PATH_TO_ISO", result.stderr)

    def test_missing_qemu_and_timeout_are_reported(self):
        self.write_stub("dirname", DIRNAME_STUB)
        self.write_stub("basename", BASENAME_STUB)
        result = self.run_script(args=[posix(self.iso)], path=str(self.stub))
        self.assertEqual(result.returncode, 1)
        self.assertIn("qemu-system-x86_64 and timeout are required.", result.stderr)

    def run_qemu(self, **stub_env):
        self.write_stub("qemu-system-x86_64", QEMU_STUB)
        env = {key: value for key, value in stub_env.items()}
        return self.run_script(args=[posix(self.iso)], env_extra=env)

    def test_boot_status_over_serial_is_verified(self):
        result = self.run_qemu()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("NEXU_STATUS: boot", result.stdout)
        self.assertIn("Headless ISO boot status verified.", result.stdout)

    def test_timeout_exit_status_is_accepted(self):
        result = self.run_qemu(QEMU_EXIT="124")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Headless ISO boot status verified.", result.stdout)

    def test_missing_boot_status_fails(self):
        result = self.run_qemu(QEMU_LOG_TEXT="")
        self.assertEqual(result.returncode, 1)
        self.assertIn("The ISO did not report the expected boot status over serial.", result.stderr)

    def test_qemu_failure_is_propagated(self):
        result = self.run_qemu(QEMU_EXIT="1", QEMU_LOG_TEXT="")
        self.assertEqual(result.returncode, 1)
        self.assertIn("QEMU failed with exit status 1.", result.stderr)


class IsoBootQemuTests(ScriptTestCase):
    """nexu-builder/test-iso-qemu.sh -- interactive QEMU argument assembly."""

    script = REPO / "nexu-builder" / "test-iso-qemu.sh"

    def setUp(self):
        super().setUp()
        self.iso = self.root / "NexusTest.iso"
        self.iso.write_bytes(b"fake iso")

    @unittest.skipIf(os.name != "nt" and Path("/dev/kvm").exists(),
                     "KVM branch is taken when /dev/kvm exists")
    def test_requires_qemu(self):
        result = self.run_script(args=[posix(self.iso)], path=str(self.stub))
        self.assertEqual(result.returncode, 1)
        self.assertIn("qemu-system-x86_64 is required.", result.stderr)

    def test_usage_error_without_arguments(self):
        result = self.run_script(args=(), path=str(self.stub))
        self.assertEqual(result.returncode, 2)
        self.assertIn("Usage: test-iso-qemu.sh PATH_TO_ISO", result.stderr)

    def recorded_argv(self, **env_extra):
        self.write_stub("qemu-system-x86_64", QEMU_ARGV_STUB)
        argv_file = self.root / f"argv-{self.case}.txt"
        env = {"QEMU_ARGV_FILE": posix(argv_file)}
        env.update(env_extra)
        result = self.run_script(args=[posix(self.iso)], env_extra=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        return argv_file.read_text(encoding="utf-8").splitlines()

    @unittest.skipIf(os.name != "nt" and Path("/dev/kvm").exists(),
                     "KVM branch is taken when /dev/kvm exists")
    def test_defaults_to_tcg_with_the_documented_resources(self):
        argv = self.recorded_argv()
        for expected in ("-accel", "tcg", "-m", "4096", "-smp", "2", "-boot", "order=d"):
            self.assertIn(expected, argv)
        self.assertIn("-cdrom", argv)
        self.assertTrue(argv[argv.index("-cdrom") + 1].endswith("NexusTest.iso"))

    @unittest.skipIf(os.name != "nt" and Path("/dev/kvm").exists(),
                     "KVM branch is taken when /dev/kvm exists")
    def test_memory_and_cpu_can_be_overridden(self):
        argv = self.recorded_argv(NEXU_QEMU_MEMORY="8192", NEXU_QEMU_CPUS="4")
        self.assertEqual(argv[argv.index("-m") + 1], "8192")
        self.assertEqual(argv[argv.index("-smp") + 1], "4")


class NexuStatusScriptTests(ScriptTestCase):
    """overlay/usr/local/bin/nexu-status.sh -- the boot sentinel CI greps for."""

    script = REPO / "nexu-builder" / "overlay" / "usr" / "local" / "bin" / "nexu-status.sh"

    def run_status(self, docker_rc="0"):
        self.write_stub(
            "systemctl",
            'case "$*" in\n  *docker.service*) exit 0 ;;\n  *) exit 1 ;;\nesac',
        )
        self.write_stub("docker", f"exit {docker_rc}")
        return self.run_script()

    def test_reports_boot_marker_services_and_docker(self):
        result = self.run_status(docker_rc="0")
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.splitlines()
        self.assertEqual(lines[0], "NEXU_STATUS: boot")
        self.assertIn("SERVICE docker: active", lines)
        self.assertIn("SERVICE postgresql: inactive", lines)
        self.assertIn("DOCKER: ready", lines)
        cgroups = [line for line in lines if line.startswith("CGROUPS: ")]
        self.assertEqual(len(cgroups), 1)
        self.assertIn(cgroups[0], ("CGROUPS: mounted", "CGROUPS: unavailable"))

    def test_reports_docker_as_unavailable(self):
        result = self.run_status(docker_rc="1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("DOCKER: unavailable", result.stdout.splitlines())


if __name__ == "__main__":
    unittest.main()
