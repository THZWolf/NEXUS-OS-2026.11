from __future__ import annotations

import unittest

from nexus_avatar import knowledge


class KnowledgeTests(unittest.TestCase):
    def test_project_overview_is_specific(self) -> None:
        text = knowledge.project_overview()
        self.assertIn("NEXUS OS 2026.11", text)
        self.assertIn("Debian 12", text)
        self.assertIn("offline", text)

    def test_install_overview_has_actionable_command(self) -> None:
        text = knowledge.install_overview()
        self.assertIn("install-avatar-godseye.sh", text)
        self.assertIn("/opt/nexus-os/avatar", text)

    def test_apps_include_local_endpoints(self) -> None:
        text = knowledge.apps_overview()
        self.assertIn("127.0.0.1:8766", text)
        self.assertIn("127.0.0.1:3001", text)
        self.assertIn("nexus-doctor", text)

    def test_model_overview_mentions_loaded_state(self) -> None:
        text = knowledge.model_overview("qwen2.5:0.5b")
        self.assertIn("qwen2.5:0.5b", text)
        self.assertIn("carregado", text)

    def test_project_context_is_compact(self) -> None:
        text = knowledge.project_context()
        self.assertIn("NEXUS OS 2026.11", text)
        self.assertIn("nexus-doctor", text)
        self.assertLess(len(text), 700)


if __name__ == "__main__":
    unittest.main()
