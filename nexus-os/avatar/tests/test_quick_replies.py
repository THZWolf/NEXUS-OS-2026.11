from __future__ import annotations

import unittest
from unittest import mock

from nexus_avatar import quick_replies, status


FAKE_STATUS = {
    "status": "ok",
    "time": "2026-12-04T12:34:56-03:00",
    "uptime_s": 25 * 60,
    "ram_total_mb": 1980,
    "ram_available_mb": 780,
    "ram_used_mb": 1200,
    "cpu_count": 2,
    "load_1": 0.25,
    "disk_total_gb": 16.0,
    "disk_used_gb": 10.0,
    "disk_free_gb": 6.0,
    "disk_percent": 63,
    "ollama": True,
    "globe": False,
    "model": "qwen2.5:0.5b",
    "loaded_model": None,
    "loaded_size_mb": 0,
}


class QuickReplyTests(unittest.TestCase):
    def test_identity(self) -> None:
        reply = quick_replies.quick_reply("Quem é você?")
        self.assertIsNotNone(reply)
        self.assertIn("Nexus", reply)

    def test_greeting(self) -> None:
        for text in ("oi", "Olá!", "bom dia", "Boa noite"):
            with self.subTest(text=text):
                reply = quick_replies.quick_reply(text)
                self.assertIsNotNone(reply)
                self.assertIn("Olá", reply)

    @mock.patch.object(status, "system_status", return_value=dict(FAKE_STATUS))
    def test_status_uses_live_numbers(self, _status: mock.Mock) -> None:
        reply = quick_replies.quick_reply("Como está o sistema?")
        self.assertIsNotNone(reply)
        self.assertIn("1200 MB de 1980 MB", reply)
        self.assertIn("25 minutos", reply)
        self.assertIn("God's Eye offline", reply)

    def test_globe(self) -> None:
        reply = quick_replies.quick_reply("O que é o God's Eye?")
        self.assertIsNotNone(reply)
        self.assertIn("127.0.0.1:3001", reply)

    def test_security(self) -> None:
        reply = quick_replies.quick_reply("Me dê uma dica de segurança")
        self.assertIsNotNone(reply)
        self.assertIn("senhas", reply)

    def test_help(self) -> None:
        reply = quick_replies.quick_reply("O que você pode fazer?")
        self.assertIsNotNone(reply)
        self.assertIn("God's Eye", reply)

    def test_thanks(self) -> None:
        self.assertEqual(
            quick_replies.quick_reply("obrigado!"),
            "De nada! Estou aqui se precisar.",
        )

    def test_project_overview(self) -> None:
        reply = quick_replies.quick_reply("O que é o NEXUS?")
        self.assertIsNotNone(reply)
        self.assertIn("NEXUS OS 2026.11", reply)
        self.assertIn("Debian 12", reply)

    def test_install_guidance(self) -> None:
        reply = quick_replies.quick_reply("Como instalar o NEXUS?")
        self.assertIsNotNone(reply)
        self.assertIn("install-avatar-godseye.sh", reply)

    def test_apps_guidance(self) -> None:
        reply = quick_replies.quick_reply("Quais aplicativos existem?")
        self.assertIsNotNone(reply)
        self.assertIn("Dashboard NEXUS", reply)
        self.assertIn("nexus-doctor", reply)

    def test_model_info(self) -> None:
        reply = quick_replies.quick_reply("Qual modelo você usa?")
        self.assertIsNotNone(reply)
        self.assertIn("qwen2.5:0.5b", reply)
        self.assertIn("379 MB", reply)

    @mock.patch.object(status, "system_status", return_value=dict(FAKE_STATUS))
    def test_time_uses_live_clock(self, _status: mock.Mock) -> None:
        reply = quick_replies.quick_reply("Que horas são?")
        self.assertIsNotNone(reply)
        self.assertIn("04/12/2026", reply)
        self.assertIn("12:34", reply)

    @mock.patch.object(status, "system_status", return_value=dict(FAKE_STATUS))
    def test_disk_uses_live_numbers(self, _status: mock.Mock) -> None:
        reply = quick_replies.quick_reply("Quanto espaço tenho no disco?")
        self.assertIsNotNone(reply)
        self.assertIn("10.0 GB", reply)
        self.assertIn("6.0 GB", reply)
        self.assertIn("63%", reply)

    @mock.patch.object(quick_replies.diagnostics, "collect", return_value={"status": "ok"})
    @mock.patch.object(
        quick_replies.diagnostics,
        "summary_text",
        return_value="Diagnóstico NEXUS: tudo certo.",
    )
    def test_diagnostics_intent(self, _summary: mock.Mock, _collect: mock.Mock) -> None:
        reply = quick_replies.quick_reply("Estou com um erro, pode diagnosticar?")
        self.assertEqual(reply, "Diagnóstico NEXUS: tudo certo.")
        _collect.assert_called_once()

    def test_version_and_credits(self) -> None:
        self.assertIn("2026.11", quick_replies.quick_reply("Qual a versão?"))
        self.assertIn("repositório", quick_replies.quick_reply("Quem criou o NEXUS?"))

    def test_goodbye(self) -> None:
        reply = quick_replies.quick_reply("tchau")
        self.assertIsNotNone(reply)
        self.assertIn("Até logo", reply)

    def test_open_question_falls_through_to_model(self) -> None:
        self.assertIsNone(quick_replies.quick_reply("Explique a teoria da relatividade."))

    def test_normalization_ignores_accents_and_punctuation(self) -> None:
        self.assertIsNotNone(quick_replies.quick_reply("QUEM É VOCÊ???"))


if __name__ == "__main__":
    unittest.main()
