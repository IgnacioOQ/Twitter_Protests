import tempfile
import unittest
from pathlib import Path

from src.common.artifacts import (
    EVERY_NOTEBOOK, LEGACY_COPY, Artifact, ArtifactMissing, Registry, RegistryError,
)
from tools import render_drive_tree as rdt

ARTIFACTS = (
    Artifact("tweets", "inputs/tweets.parquet", "input", LEGACY_COPY, "Selected tweets.", source="Data/x.parquet"),
    Artifact("counts", "data/01_census/counts.csv", "derived", "01/01", "Daily counts."),
    Artifact("runs", "runs/", "report", EVERY_NOTEBOOK, "Run reports."),
)

EXPECTED_TREE = """\
BLM/
├── inputs/
│   └── tweets.parquet  [legacy copy]
├── data/
│   └── 01_census/
│       └── counts.csv  [01/01]
└── runs/               [every notebook]
"""


class RegistryTest(unittest.TestCase):
    def test_duplicate_key_refused(self):
        with self.assertRaises(RegistryError):
            Registry([ARTIFACTS[1], Artifact("counts", "other.csv", "derived", "01/02", "x")])

    def test_duplicate_path_refused(self):
        with self.assertRaises(RegistryError):
            Registry([ARTIFACTS[1], Artifact("other", ARTIFACTS[1].path, "derived", "01/02", "x")])

    def test_escaping_paths_refused(self):
        for path in ("../WLF/x.csv", "data/../../x.csv", "/content/x.csv", "", "./x.csv"):
            with self.subTest(path=path), self.assertRaises(RegistryError):
                Artifact("x", path, "derived", "01/01", "x")

    def test_bad_kind_and_writer_refused(self):
        with self.assertRaises(RegistryError):
            Artifact("x", "x.csv", "table", "01/01", "x")
        with self.assertRaises(RegistryError):
            Artifact("x", "x.csv", "derived", "notebook one", "x")

    def test_legacy_copy_needs_source(self):
        with self.assertRaises(RegistryError):
            Artifact("x", "inputs/x.csv", "input", LEGACY_COPY, "x")

    def test_declaration_order(self):
        self.assertEqual([a.key for a in Registry(ARTIFACTS)], ["tweets", "counts", "runs"])

    def test_path_and_require(self):
        with tempfile.TemporaryDirectory() as tmp:
            registry = Registry(ARTIFACTS, root=Path(tmp))
            expected = Path(tmp) / "data" / "01_census" / "counts.csv"
            self.assertEqual(registry.path("counts"), expected)
            with self.assertRaises(ArtifactMissing) as ctx:
                registry.require("counts")
            self.assertIn("counts", str(ctx.exception))
            self.assertIn(str(expected), str(ctx.exception))
            expected.parent.mkdir(parents=True)
            expected.write_text("x")
            self.assertEqual(registry.require("counts"), expected)

    def test_rootless_registry_refuses_paths(self):
        with self.assertRaises(RegistryError):
            Registry(ARTIFACTS).path("counts")

    def test_unknown_key_names_it(self):
        with self.assertRaises(KeyError) as ctx:
            Registry(ARTIFACTS).artifact("nope")
        self.assertIn("nope", str(ctx.exception))

    def test_keys_of_kind(self):
        self.assertEqual(Registry(ARTIFACTS).keys_of_kind("input"), ["tweets"])


class RenderTest(unittest.TestCase):
    def test_tree_is_stable(self):
        first = rdt.render(Registry(ARTIFACTS), "BLM")
        self.assertEqual(first, EXPECTED_TREE)
        self.assertEqual(rdt.render(Registry(ARTIFACTS), "BLM"), first)

    def test_check_and_write(self):
        document = ("# Doc\n\n<!-- drive-tree:begin (generated) -->\n```text\n```\n"
                    "<!-- drive-tree:end -->\n\nafter\n")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "DOC.md"
            path.write_text(rdt.replace_block(document, EXPECTED_TREE))
            self.assertEqual(rdt.check(path, EXPECTED_TREE), [])
            self.assertTrue(path.read_text().endswith("<!-- drive-tree:end -->\n\nafter\n"))
            # One line different: the check must fail.
            path.write_text(path.read_text().replace("[01/01]", "[01/02]"))
            self.assertNotEqual(rdt.check(path, EXPECTED_TREE), [])

    def test_document_without_block_is_refused(self):
        with self.assertRaises(ValueError):
            rdt.replace_block("# no block\n", EXPECTED_TREE)

    def test_pipeline_documents_match_their_registries(self):
        root = Path(__file__).resolve().parents[1]
        for pipeline, document in (("blm", "blm/BLM_PIPELINE.md"), ("wlf", "wlf/WLF_PIPELINE.md")):
            with self.subTest(pipeline=pipeline):
                self.assertEqual(rdt.check(root / document, rdt.render_pipeline(pipeline)), [])


if __name__ == "__main__":
    unittest.main()
