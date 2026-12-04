import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PACKAGE_LIST = PROJECT_ROOT / "iso" / "config" / "package-lists" / "nexus.list.chroot"


class DefensiveIsoProfileTests(unittest.TestCase):
    def test_excludes_intrusion_packages(self):
        packages = {
            package.split("/", maxsplit=1)[0]
            for package in PACKAGE_LIST.read_text(encoding="utf-8").split()
        }
        excluded = {
            "aircrack-ng",
            "ettercap-text-only",
            "hashcat",
            "hydra",
            "john",
            "nmap",
            "recon-ng",
            "sqlmap",
            "wifite",
        }
        self.assertTrue(excluded.isdisjoint(packages), excluded & packages)

    def test_includes_defensive_tools(self):
        packages = {
            package.split("/", maxsplit=1)[0]
            for package in PACKAGE_LIST.read_text(encoding="utf-8").split()
        }
        included = {"apparmor", "clamav", "lynis", "suricata", "yara"}
        self.assertTrue(included.issubset(packages), included - packages)

    def test_includes_x11_and_service_runtime_dependencies(self):
        packages = {
            package.split("/", maxsplit=1)[0]
            for package in PACKAGE_LIST.read_text(encoding="utf-8").split()
        }
        required = {
            "xorg",
            "xserver-xorg",
            "lightdm",
            "lightdm-gtk-greeter",
            "dbus-x11",
            "polkitd",
            "accountsservice",
            "python3",
            "python3-fastapi",
            "python3-uvicorn",
            "python3-pydantic",
            "python3-cryptography",
            "nodejs",
            "docker.io",
            "postgresql",
        }
        self.assertTrue(required.issubset(packages), required - packages)

    def test_selects_suricata_and_dependency_from_official_bookworm_backports(self):
        packages = PACKAGE_LIST.read_text(encoding="utf-8").split()
        self.assertTrue(
            {"libhtp2/bookworm-backports", "suricata/bookworm-backports"}.issubset(packages)
        )


if __name__ == "__main__":
    unittest.main()
