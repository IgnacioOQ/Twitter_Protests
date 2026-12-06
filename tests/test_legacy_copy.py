import tempfile
import unittest
from pathlib import Path

from src.common import legacy_copy
from src.common.artifacts import EVERY_NOTEBOOK, LEGACY_COPY, Artifact, Registry

ARTIFACTS = (
    Artifact("a", "inputs/x/a.csv", "input", LEGACY_COPY, "A.", source="Legacy Folder/Data/a.csv"),
    Artifact("b", "inputs/x/b.pkl", "input", LEGACY_COPY, "B.", source="Legacy Folder/Data/sub/b.pkl"),
    Artifact("c", "inputs/c.json", "input", LEGACY_COPY, "C.", source="Legacy Folder/c.json"),
    Artifact("runs", "runs/", "report", EVERY_NOTEBOOK, "Run reports."),
)


class LegacyCopyTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.legacy = base / "Uni" / "Legacy Folder"
        self.root = base / "project" / "BLM"
        for rel, text in (("Data/a.csv", "1,2\n"), ("Data/sub/b.pkl", "bb")):
            path = self.legacy / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        self.registry = Registry(ARTIFACTS, root=self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def test_folder_name(self):
        self.assertEqual(legacy_copy.legacy_folder_name(self.registry), "Legacy Folder")

    def test_two_legacy_folders_are_refused(self):
        other = ARTIFACTS + (Artifact("d", "inputs/d.csv", "input", LEGACY_COPY, "D.", source="Other/d.csv"),)
        with self.assertRaises(ValueError):
            legacy_copy.legacy_folder_name(Registry(other, root=self.root))

    def test_plan_then_copy_then_resume(self):
        plan = legacy_copy.plan_copy(self.registry, self.legacy)
        self.assertEqual((len(plan.to_copy), plan.missing, plan.present, plan.declared), (2, ["c"], [], 3))
        self.assertEqual(plan.bytes_to_copy, 6)
        copied = legacy_copy.copy_planned(plan, log=lambda line: None)
        self.assertEqual(copied, (2, 6))
        self.assertEqual((self.root / "inputs/x/b.pkl").read_text(), "bb")
        self.assertFalse(list(self.root.rglob("*.partial")))
        again = legacy_copy.plan_copy(self.registry, self.legacy)
        self.assertEqual((len(again.to_copy), sorted(again.present)), (0, ["a", "b"]))

    def test_a_truncated_target_is_copied_again(self):
        target = self.root / "inputs/x/a.csv"
        target.parent.mkdir(parents=True)
        target.write_text("1")
        plan = legacy_copy.plan_copy(self.registry, self.legacy)
        self.assertIn("a", [a.key for a, _, _ in plan.to_copy])

    def test_the_legacy_folder_is_not_written(self):
        before = sorted((p, p.stat().st_mtime_ns) for p in self.legacy.rglob("*"))
        legacy_copy.copy_planned(legacy_copy.plan_copy(self.registry, self.legacy), log=lambda line: None)
        self.assertEqual(sorted((p, p.stat().st_mtime_ns) for p in self.legacy.rglob("*")), before)


if __name__ == "__main__":
    unittest.main()
