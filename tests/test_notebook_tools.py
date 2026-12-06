import copy
import json
import tempfile
import unittest
from pathlib import Path

from tests.fixtures import notebooks as fixtures
from tools import check_notebooks, create_notebook, normalize_notebook
from tools import notebooks as nbt


class NotebookToolsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, nb, name="nb.ipynb"):
        path = self.dir / name
        nbt.write(nb, path)
        return path

    def assertFails(self, nb, fragment):
        problems = check_notebooks.check_notebook(self.write(nb))
        self.assertTrue(any(fragment in p for p in problems), f"expected {fragment!r} in {problems}")

    # Creation.

    def test_created_notebook_passes_and_loads(self):
        for pipeline in nbt.PIPELINES:
            path = create_notebook.create(pipeline, "00_setup", "00_environment_check", repo_root=self.dir)
            self.assertEqual(path, self.dir / pipeline / "notebooks/00_setup/00_environment_check.ipynb")
            nb = json.loads(path.read_text())
            self.assertEqual(check_notebooks.check_notebook(path), [])
            self.assertEqual((nb["nbformat"], nb["nbformat_minor"]), (4, 0))
            self.assertTrue(all("id" in c["metadata"] and "id" not in c for c in nb["cells"]))
            section_ids = [cid for _, cid in nbt.h1_headings(nb)[1:]]
            self.assertEqual(nb["metadata"]["colab"]["collapsed_sections"], section_ids)
            self.assertEqual(len(section_ids), len(nbt.SECTIONS))

    def test_create_refuses_to_overwrite(self):
        create_notebook.create("blm", "00_setup", "00_environment_check", repo_root=self.dir)
        with self.assertRaises(FileExistsError):
            create_notebook.create("blm", "00_setup", "00_environment_check", repo_root=self.dir)

    def test_bad_names_refused(self):
        with self.assertRaises(ValueError):
            create_notebook.create("blm", "census", "01_x", repo_root=self.dir)

    def test_serialization_is_stable(self):
        nb = fixtures.clean()
        path = self.write(nb)
        self.assertEqual(path.read_text(), nbt.dumps(json.loads(path.read_text())))

    # Checker failures.

    def test_output_fails(self):
        nb = fixtures.clean()
        cell = next(c for c in nb["cells"] if c["cell_type"] == "code")
        cell["outputs"] = [{"name": "stdout", "output_type": "stream", "text": ["x\n"]}]
        self.assertFails(nb, "has outputs")

    def test_execution_count_fails(self):
        nb = fixtures.clean()
        next(c for c in nb["cells"] if c["cell_type"] == "code")["execution_count"] = 1
        self.assertFails(nb, "execution count")

    def test_edited_bootstrap_fails(self):
        nb = fixtures.clean()
        cell = next(c for c in nb["cells"] if c["metadata"]["id"] == "setup-bootstrap")
        cell["source"] = nbt.make_source(nbt.BOOTSTRAP.replace('REPO_REF = "main"', 'REPO_REF = "dev"'))
        self.assertFails(nb, "bootstrap")

    def test_literal_drive_path_fails(self):
        nb = fixtures.clean()
        cell = next(c for c in nb["cells"] if c["metadata"]["id"] == "load")
        cell["source"] = nbt.make_source("df = open('/content/drive/" + "My Drive/x.csv')")
        self.assertFails(nb, "literal")

    def test_colab_provenance_fails(self):
        nb = fixtures.clean()
        nb["metadata"]["colab"]["provenance"] = [{"file_id": "1" + "x" * 32, "timestamp": 1}]
        self.assertFails(nb, "provenance")

    def test_drive_file_id_in_cell_metadata_fails(self):
        nb = fixtures.clean()
        nb["cells"][3]["metadata"]["fileId"] = "1" + "x" * 32
        self.assertFails(nb, "Drive file id")

    def test_missing_metadata_fails(self):
        nb = fixtures.clean()
        del nb["cells"][3]["metadata"]
        self.assertFails(nb, "no metadata dict")

    def test_top_level_id_fails(self):
        nb = fixtures.clean()
        nb["cells"][3]["id"] = "x"
        self.assertFails(nb, "top-level id")

    def test_missing_section_fails(self):
        nb = fixtures.clean()
        nb["cells"] = [c for c in nb["cells"] if c["metadata"]["id"] != "sec-save"]
        self.assertFails(nb, "missing level-one sections")

    def test_cross_pipeline_import_fails(self):
        nb = fixtures.clean("blm")
        cell = next(c for c in nb["cells"] if c["metadata"]["id"] == "setup-src")
        cell["source"] = nbt.make_source("from src.wlf.paths import ARTIFACTS")
        self.assertFails(nb, "imports src.wlf")

    def test_wrong_setup_call_fails(self):
        nb = fixtures.clean()
        cell = next(c for c in nb["cells"] if c["metadata"]["id"] == "setup-env")
        cell["source"] = nbt.make_source('ENV = None')
        self.assertFails(nb, "second code cell")

    def test_run_report_cells_required(self):
        for cell_id, fragment in (("report-start", "RunReport(ENV"), ("run-report", "REPORT.write()")):
            with self.subTest(cell=cell_id):
                nb = fixtures.clean()
                nb["cells"] = [c for c in nb["cells"] if c["metadata"]["id"] != cell_id]
                self.assertFails(nb, fragment)

    def test_report_id_must_match_location(self):
        path = create_notebook.create("wlf", "02_census", "03_daily", repo_root=self.dir)
        self.assertEqual(check_notebooks.check_notebook(path, repo_root=self.dir), [])
        nb = nbt.read(path)
        cell = next(c for c in nb["cells"] if c["metadata"]["id"] == "report-start")
        cell["source"] = nbt.make_source(nbt.source_text(cell).replace('"02/03"', '"02/04"'))
        nbt.write(nb, path)
        problems = check_notebooks.check_notebook(path, repo_root=self.dir)
        self.assertTrue(any("location gives '02/03'" in p for p in problems), problems)

    def test_notebook_in_wrong_pipeline_folder_fails(self):
        path = create_notebook.create("blm", "01_census", "01_daily", repo_root=self.dir)
        target = self.dir / "wlf" / "notebooks" / "01_census" / "01_daily.ipynb"
        target.parent.mkdir(parents=True)
        path.rename(target)
        problems = check_notebooks.check_notebook(target, repo_root=self.dir)
        self.assertTrue(any("calls setup('blm')" in p for p in problems), problems)

    def test_empty_set_passes(self):
        original = check_notebooks.tracked_notebooks
        try:
            check_notebooks.tracked_notebooks = lambda: []
            self.assertEqual(check_notebooks.main([]), 0)
        finally:
            check_notebooks.tracked_notebooks = original

    # Normalizer.

    def test_normalizing_executed_restores_clean_form(self):
        clean = fixtures.clean()
        executed_path = self.dir / "executed.ipynb"
        executed_path.write_text(json.dumps(fixtures.executed(), indent=2, ensure_ascii=False))
        self.assertNotEqual(check_notebooks.check_notebook(executed_path), [])

        target = self.write(clean, "target.ipynb")
        normalize_notebook.main([str(executed_path), str(target)])
        self.assertEqual(check_notebooks.check_notebook(target), [])
        normalized = nbt.read(target)
        self.assertEqual(nbt.code_sources(normalized), nbt.code_sources(clean))
        self.assertEqual(target.read_text(), nbt.dumps(clean))

    def test_normalizing_without_target_uses_template_metadata(self):
        executed_path = self.dir / "executed.ipynb"
        executed_path.write_text(json.dumps(fixtures.executed()))
        target = self.dir / "new.ipynb"
        normalize_notebook.main([str(executed_path), str(target)])
        self.assertEqual(check_notebooks.check_notebook(target), [])
        self.assertNotIn("executionInfo", target.read_text())
        self.assertNotIn("accelerator", target.read_text())

    def test_normalizer_refuses_to_change_code(self):
        executed = fixtures.executed()
        broken = copy.deepcopy(executed)
        original = normalize_notebook.nbt.make_source
        try:
            normalize_notebook.nbt.make_source = lambda text: original(text + "\n# changed")
            with self.assertRaises(AssertionError):
                normalize_notebook.normalize(broken)
        finally:
            normalize_notebook.nbt.make_source = original

    # The bootstrap: the repo is public, so the clone carries no credential.

    def test_bootstrap_carries_no_credential(self):
        for marker in ("ghp_", "github_pat_", "token", "userdata", "@github.com"):
            self.assertNotIn(marker, nbt.BOOTSTRAP)
        self.assertNotIn("%cd", nbt.BOOTSTRAP)
        self.assertNotIn("!git", nbt.BOOTSTRAP)

    def test_bootstrap_compiles(self):
        compile(nbt.BOOTSTRAP, "bootstrap", "exec")
        for cell in fixtures.clean()["cells"]:
            if cell["cell_type"] == "code":
                compile(nbt.source_text(cell), cell["metadata"]["id"], "exec")


if __name__ == "__main__":
    unittest.main()
