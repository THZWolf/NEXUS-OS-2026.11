import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "update_kali_catalog.py"
SPEC = importlib.util.spec_from_file_location("update_kali_catalog", SCRIPT)
catalog = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(catalog)

PAYLOAD_PREFIX = "window.NEXUS_KALI_TOOLS = "
DEFAULT_DESCRIPTION = (
    "Ferramenta listada no catálogo oficial Kali; consulte a documentação "
    "da ferramenta para detalhes."
)

SAMPLE_HTML = """
<html><body>
<a href="https://www.kali.org/tools/nmap/">nmap</a>
<a href="https://www.kali.org/tools/nmap/#nmap" title="nmap package">nmap</a>
<a href="https://www.kali.org/tools/nmap/#-sV" title="nmap command">nmap</a>
<a href="https://www.kali.org/tools/sleuthkit/">  The   Sleuth  Kit  </a>
<a href="https://www.kali.org/tools/-">-</a>
<a href="https://www.kali.org/tools/all-tools">All tools</a>
<a href="https://www.kali.org/tools/top-100">Top 100</a>
<a href="https://evil.example/tools/evil/">evil</a>
<a href="https://www.kali.org/tools/">index</a>
<a href="https://www.kali.org/tools/deep/nested/">deep</a>
<a href="https://www.kali.org/tools/emptytext/"></a>
<a href="https://www.kali.org/blog/news">news</a>
<a href="/tools/relative/">relative</a>
</body></html>
"""


class ToolIndexParserTests(unittest.TestCase):
    def parse(self, html):
        parser = catalog.ToolIndexParser()
        parser.feed(html)
        return parser.links

    def test_captures_anchor_attributes_and_text(self):
        links = self.parse('<a href="/tools/nmap/" title="nmap">nmap</a>')
        self.assertEqual(links, [({"href": "/tools/nmap/", "title": "nmap"}, "nmap")])

    def test_collapses_whitespace_in_anchor_text(self):
        links = self.parse('<a href="/x">  hello   world  </a>')
        self.assertEqual(links[0][1], "hello world")

    def test_strips_dollar_signs_from_anchor_text(self):
        links = self.parse('<a href="/x">n$map</a>')
        self.assertEqual(links[0][1], "nmap")

    def test_valueless_attributes_become_empty_strings(self):
        links = self.parse("<a href disabled>x</a>")
        self.assertEqual(links[0][0], {"href": "", "disabled": ""})

    def test_collects_text_from_nested_elements(self):
        links = self.parse('<a href="/x"><code>nmap</code></a>')
        self.assertEqual(links[0][1], "nmap")

    def test_ignores_text_outside_anchors(self):
        self.assertEqual(self.parse("plain text with no links"), [])

    def test_keeps_links_in_document_order(self):
        links = self.parse('<a href="/1">one</a>text<a href="/2">two</a>')
        self.assertEqual([text for _, text in links], ["one", "two"])


class CategoryTests(unittest.TestCase):
    def test_curated_slug_wins(self):
        self.assertEqual(catalog.category_for("burpsuite"), "Web")
        self.assertEqual(catalog.category_for("msf"), "Exploração em laboratório")

    def test_falls_back_to_rules(self):
        self.assertEqual(catalog.category_for("sleuthkit"), "Forense")
        self.assertEqual(
            catalog.category_for("phishingkit"), "Engenharia social e treinamento"
        )

    def test_first_matching_rule_wins(self):
        # "hash" (Senhas, earlier) beats "web" (Web, later).
        self.assertEqual(catalog.category_for("hashweb"), "Senhas e autenticação")

    def test_default_category_when_nothing_matches(self):
        self.assertEqual(catalog.category_for("unclassified-tool"), "Outras ferramentas")


class BuildCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tools = catalog.build_catalog(SAMPLE_HTML)
        cls.by_id = {entry["id"]: entry for entry in cls.tools}

    def test_only_well_formed_kali_tool_links_become_entries(self):
        self.assertEqual([entry["id"] for entry in self.tools], ["-", "nmap", "sleuthkit"])

    def test_entries_are_sorted_case_insensitively(self):
        ids = [str(entry["id"]) for entry in self.tools]
        self.assertEqual(ids, sorted(ids, key=str.casefold))

    def test_curated_entry_gets_description_category_and_aliases(self):
        nmap = self.by_id["nmap"]
        self.assertEqual(nmap["name"], "nmap")
        self.assertEqual(nmap["url"], "https://www.kali.org/tools/nmap/")
        self.assertEqual(nmap["category"], "Descoberta e OSINT")
        self.assertEqual(nmap["description"], catalog.CURATED["nmap"][1])
        self.assertEqual(nmap["package"], "nmap")
        self.assertEqual(nmap["packages"], ["nmap"])
        self.assertEqual(nmap["commands"], ["-sV"])
        self.assertEqual(nmap["initial"], "n")
        self.assertEqual(nmap["installState"], "kali-required")
        for alias in ("nmap", "-sV", "mapear rede", "sondar portas"):
            self.assertIn(alias, nmap["aliases"])

    def test_uncurated_entry_gets_rule_category_and_default_description(self):
        sleuthkit = self.by_id["sleuthkit"]
        self.assertEqual(sleuthkit["name"], "The Sleuth Kit")
        self.assertEqual(sleuthkit["category"], "Forense")
        self.assertEqual(sleuthkit["description"], DEFAULT_DESCRIPTION)
        self.assertEqual(sleuthkit["packages"], ["sleuthkit"])
        self.assertEqual(sleuthkit["commands"], [])

    def test_non_alphanumeric_slug_falls_back_to_hash_initial(self):
        entry = self.by_id["-"]
        self.assertEqual(entry["initial"], "#")
        self.assertEqual(entry["category"], "Outras ferramentas")

    def test_curated_default_description_constant(self):
        self.assertEqual(len(catalog.CURATED["nmap"]), 3)
        self.assertIsInstance(catalog.CURATED["nmap"][2], list)


class PayloadTests(unittest.TestCase):
    def test_wraps_json_in_the_expected_assignment(self):
        payload = catalog.render_payload([{"id": "x"}])
        self.assertEqual(payload, 'window.NEXUS_KALI_TOOLS = [{"id":"x"}];\n')

    def test_keeps_non_ascii_characters_raw(self):
        self.assertIn("áé", catalog.render_payload([{"name": "áé"}]))

    def test_round_trips_through_json(self):
        tools = catalog.build_catalog(SAMPLE_HTML)
        payload = catalog.render_payload(tools)
        body = payload.removeprefix(PAYLOAD_PREFIX).removesuffix(";\n")
        self.assertEqual(json.loads(body), tools)


class MainCliTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.input_html = self.root / "index.html"
        self.input_html.write_text(SAMPLE_HTML, encoding="utf-8")

    def tearDown(self):
        self.temporary.cleanup()

    def test_generates_payload_from_an_input_file(self):
        output = self.root / "out" / "kali-tools-data.js"
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            exit_code = catalog.main(
                ["--input-html", str(self.input_html), "--output", str(output)]
            )
        self.assertEqual(exit_code, 0)
        self.assertIn("Generated 3 Kali directory entries", stdout.getvalue())
        payload = output.read_text(encoding="utf-8")
        body = payload.removeprefix(PAYLOAD_PREFIX).removesuffix(";\n")
        self.assertEqual(len(json.loads(body)), 3)

    def test_missing_input_file_fails_fast(self):
        with self.assertRaises(FileNotFoundError):
            catalog.main(
                ["--input-html", str(self.root / "absent.html"),
                 "--output", str(self.root / "out.js")]
            )


class CommittedDataFileTests(unittest.TestCase):
    """Guard the generated catalog that kali-tools.html ships with."""

    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[2] / "nexus-os" / "kali-tools-data.js"
        cls.payload = path.read_text(encoding="utf-8")
        body = cls.payload.removeprefix(PAYLOAD_PREFIX).removesuffix(";\n")
        cls.tools = json.loads(body)

    def test_payload_has_the_expected_shape(self):
        self.assertTrue(self.payload.startswith(PAYLOAD_PREFIX))
        self.assertTrue(self.payload.endswith(";\n"))

    def test_catalog_is_substantial(self):
        self.assertGreaterEqual(len(self.tools), 100)

    def test_every_entry_has_the_required_fields(self):
        required = {
            "id", "name", "url", "package", "packages", "commands",
            "category", "description", "aliases", "initial", "installState",
        }
        for entry in self.tools:
            with self.subTest(tool=entry.get("id")):
                self.assertTrue(required <= set(entry), required - set(entry))
                self.assertEqual(entry["installState"], "kali-required")
                self.assertTrue(entry["packages"])
                self.assertEqual(len(entry["initial"]), 1)
                self.assertIn(entry["id"], entry["aliases"])

    def test_entries_are_sorted(self):
        ids = [str(entry["id"]) for entry in self.tools]
        self.assertEqual(ids, sorted(ids, key=str.casefold))

    def test_curated_nmap_entry_is_present(self):
        nmap = next(e for e in self.tools if e["id"] == "nmap")
        self.assertEqual(nmap["category"], "Descoberta e OSINT")


if __name__ == "__main__":
    unittest.main()
