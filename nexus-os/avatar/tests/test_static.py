from __future__ import annotations

import unittest

from nexus_avatar import web


class StaticResolutionTests(unittest.TestCase):
    def test_root_and_index(self) -> None:
        for path in ("/", "/index.html", "/index.html?x=1"):
            with self.subTest(path=path):
                resolved = web.resolve_static(path.split("?", 1)[0])
                self.assertIsNotNone(resolved)
                self.assertEqual(resolved[0].name, "index.html")
                self.assertTrue(resolved[1].startswith("text/html"))

    def test_known_assets(self) -> None:
        for name in ("app.js", "styles.css", "three.module.js", "nexus-avatar.svg"):
            with self.subTest(name=name):
                resolved = web.resolve_static(f"/{name}")
                self.assertIsNotNone(resolved)
                self.assertEqual(resolved[0].name, name)

    def test_js_modules(self) -> None:
        for name in ("state.js", "scene.js", "chat.js", "status.js", "dashboard.js"):
            with self.subTest(name=name):
                resolved = web.resolve_static(f"/js/{name}")
                self.assertIsNotNone(resolved)
                self.assertEqual(resolved[0].name, name)
                self.assertEqual(resolved[1], "text/javascript; charset=utf-8")

    def test_rejects_traversal_and_unknown_files(self) -> None:
        for path in (
            "/js/../server.py",
            "/js/../../AGENTS.md",
            "/../server.py",
            "/nexus_avatar/web.py",
            "/js/not-js.css",
            "/missing.html",
            "/js/missing.js",
        ):
            with self.subTest(path=path):
                self.assertIsNone(web.resolve_static(path))

    def test_rejects_js_outside_js_directory(self) -> None:
        self.assertIsNone(web.resolve_static("/js/../app.js"))


if __name__ == "__main__":
    unittest.main()
