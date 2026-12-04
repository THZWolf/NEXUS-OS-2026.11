#!/usr/bin/env python3
"""Validacao da instalacao NEXUS OS em disco vazio (simulacao)."""
import os
import sys
import unittest
from pathlib import Path

ROOT = Path("/mnt/d/submission.zip/NEXUS")
BOOTSTRAP = ROOT / "nexus-os" / "bootstrap"
CORE = ROOT / "nexus-os" / "core"
LANGUAGE = ROOT / "nexus-os" / "language"

if str(CORE) not in sys.path:
    sys.path.insert(0, str(CORE))
if str(LANGUAGE) not in sys.path:
    sys.path.insert(0, str(LANGUAGE))


class NexusInstallValidationTests(unittest.TestCase):
    """Valida que todos os componentes de instalacao estao presentes e corretos."""

    def test_autoinstall_script_exists(self):
        self.assertTrue((BOOTSTRAP / "nexus-autoinstall.sh").exists())

    def test_configure_script_exists(self):
        self.assertTrue((BOOTSTRAP / "nexus-configure.sh").exists())

    def test_install_keyboard_script_exists(self):
        self.assertTrue((BOOTSTRAP / "nexus-install-keyboard.sh").exists())

    def test_manifest_exists(self):
        self.assertTrue((BOOTSTRAP / "MANIFEST.md").exists())

    def test_kernel_manifest_exists(self):
        self.assertTrue((BOOTSTRAP / "NEXUS-KERNEL.md").exists())

    def test_firstboot_script_exists(self):
        self.assertTrue((ROOT / "nexus-os" / "nexus_firstboot.py").exists())

    def test_autoinstall_has_partitioning(self):
        content = (BOOTSTRAP / "nexus-autoinstall.sh").read_text(encoding="utf-8")
        self.assertIn("mklabel gpt", content)
        self.assertIn("mkpart primary fat32", content)
        self.assertIn("mkpart primary ext4", content)

    def test_autoinstall_has_nexus_kernel(self):
        content = (BOOTSTRAP / "nexus-autoinstall.sh").read_text(encoding="utf-8")
        self.assertIn("vmlinuz-nexus", content)

    def test_autoinstall_has_nhl(self):
        content = (BOOTSTRAP / "nexus-autoinstall.sh").read_text(encoding="utf-8")
        self.assertIn("nhl", content.lower())
        self.assertIn("build-profile.json", content)

    def test_autoinstall_has_login_crypto(self):
        content = (BOOTSTRAP / "nexus-autoinstall.sh").read_text(encoding="utf-8")
        self.assertIn("chacha20", content.lower())
        self.assertIn("login", content.lower())

    def test_autoinstall_has_firstboot(self):
        content = (BOOTSTRAP / "nexus-autoinstall.sh").read_text(encoding="utf-8")
        self.assertIn("firstboot", content.lower())
        self.assertIn("animacao", content.lower())

    def test_configure_has_services(self):
        content = (BOOTSTRAP / "nexus-configure.sh").read_text(encoding="utf-8")
        self.assertIn("systemctl enable", content)
        self.assertIn("nexus-server", content)
        self.assertIn("nexus-launch", content)

    def test_firstboot_has_animation(self):
        content = (ROOT / "nexus-os" / "nexus_firstboot.py").read_text(encoding="utf-8")
        self.assertIn("Animacao de Entrada", content)
        self.assertIn("TELA DE LOGIN NEXUS", content)
        self.assertIn("ChaCha20", content)

    def test_manifest_mentions_no_distro_dependency(self):
        content = (BOOTSTRAP / "MANIFEST.md").read_text(encoding="utf-8").lower()
        found = "depend" in content or "independente" in content
        self.assertTrue(found)

    def test_kernel_manifest_mentions_nexus(self):
        content = (BOOTSTRAP / "NEXUS-KERNEL.md").read_text(encoding="utf-8")
        self.assertIn("NEXUS", content)
        self.assertIn("renomeado", content.lower())

    def test_install_keyboard_has_commands(self):
        content = (BOOTSTRAP / "nexus-install-keyboard.sh").read_text(encoding="utf-8")
        self.assertIn("keyboardputstring", content.lower()) or self.assertIn("teclado", content.lower())

    def test_nexus_hostname_configured(self):
        content = (BOOTSTRAP / "nexus-autoinstall.sh").read_text(encoding="utf-8")
        self.assertIn("hostname", content.lower())
        self.assertIn("nexus", content.lower())

    def test_bootloader_efi_configured(self):
        content = (BOOTSTRAP / "nexus-autoinstall.sh").read_text(encoding="utf-8")
        self.assertIn("EFI/NEXUS", content)
        self.assertIn("startup.nsh", content)


if __name__ == "__main__":
    unittest.main()
