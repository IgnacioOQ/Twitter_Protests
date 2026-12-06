import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from src.common import run_report
from src.common.artifacts import EVERY_NOTEBOOK, LEGACY_COPY, Artifact, Registry
from src.common.run_report import ReportError, RunReport

COMMIT = "0123456789012345678901234567890123456789"  # 40 hex chars, with a 15+ digit run on purpose

ARTIFACTS = (
    Artifact("tweets", "inputs/tweets.parquet", "input", LEGACY_COPY, "x", source="Data/x"),
    Artifact("daily", "data/01/daily.csv", "derived", "01/01", "x"),
    Artifact("runs", "runs/", "report", EVERY_NOTEBOOK, "x"),
)


def make_env(root: Path, pipeline="blm", dirty=False):
    return SimpleNamespace(pipeline=pipeline, commit=COMMIT, dirty=dirty, root=root,
                           registry=Registry(ARTIFACTS, root=root))


def valid_report(**changes) -> dict:
    report = {
        "schema": 1, "pipeline": "blm", "notebook_id": "01/01", "commit": COMMIT, "dirty": False,
        "started_utc": "2026-12-05T10:00:00+00:00", "ended_utc": "2026-12-05T10:01:00+00:00",
        "smoke_test": True, "seed": 42, "params": {"SMOKE_TEST": True, "SEED": 42},
        "artifacts": {"read": {}, "written": {}}, "counts": {"tweets": 10}, "metrics": {},
    }
    report.update(changes)
    return report


class RunReportTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "BLM"
        self.env = make_env(self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def report(self):
        return RunReport(self.env, "01/01", {"SMOKE_TEST": True, "SMOKE_TEST_N": 100, "SEED": 7})

    def test_valid_report_writes_and_reads_back(self):
        report = self.report()
        report.artifact("tweets", rows=100)
        report.artifact("daily", rows=31, bytes=2048)
        report.count("tweets_kept", 90)
        report.metric("share_retweets", 0.4123456789012345)
        path = report.write()
        self.assertEqual(path.parent, self.root / "runs")
        data = json.loads(path.read_text())
        self.assertEqual(run_report.validate(data), [])
        self.assertEqual(data["artifacts"], {"read": {"tweets": {"rows": 100}},
                                             "written": {"daily": {"rows": 31, "bytes": 2048}}})
        self.assertEqual(data["counts"], {"tweets_kept": 90})
        self.assertEqual((data["commit"], data["dirty"], data["smoke_test"], data["seed"]), (COMMIT, False, True, 7))
        self.assertEqual(data["pipeline"], "blm")

    def test_filename_pattern(self):
        path = self.report().write()
        match = run_report.FILENAME.match(path.name)
        self.assertIsNotNone(match, path.name)
        self.assertEqual(match["nb"], "01-01")

    def test_id_sized_number_refused_and_named(self):
        report = self.report()
        report.count("tweet_id", 1234567890123456789)
        with self.assertRaises(ReportError) as ctx:
            report.write()
        self.assertIn("counts.tweet_id", str(ctx.exception))
        self.assertFalse((self.root / "runs").exists() and any((self.root / "runs").iterdir()))

    def test_digit_run_in_string_refused(self):
        report = RunReport(self.env, "01/01", {"SMOKE_TEST": True, "SEED": 1, "note": "user 1234567890123456789"})
        with self.assertRaises(ReportError) as ctx:
            report.write()
        self.assertIn("params.note", str(ctx.exception))

    def test_long_string_refused_and_named(self):
        report = RunReport(self.env, "01/01", {"SMOKE_TEST": True, "SEED": 1, "example": "x" * 200})
        with self.assertRaises(ReportError) as ctx:
            report.write()
        self.assertIn("params.example", str(ctx.exception))
        self.assertIn("200 characters", str(ctx.exception))

    def test_integral_float_id_refused(self):
        self.assertTrue(run_report.validate(valid_report(metrics={"m": 1.2345678901234567e18})))

    def test_commit_with_digit_run_accepted_but_bad_commit_refused(self):
        self.assertEqual(run_report.validate(valid_report()), [])
        self.assertTrue(run_report.validate(valid_report(commit="not a commit")))

    def test_missing_field_and_wrong_types(self):
        broken = valid_report()
        del broken["seed"]
        self.assertIn("missing field 'seed'", run_report.validate(broken))
        self.assertTrue(run_report.validate(valid_report(counts={"n": 1.5})))
        self.assertTrue(run_report.validate(valid_report(dirty="no")))

    def test_bad_inputs_refused_early(self):
        with self.assertRaises(ReportError):
            RunReport(self.env, "1/1", {"SMOKE_TEST": True, "SEED": 1})
        with self.assertRaises(ReportError):
            RunReport(self.env, "01/01", {"SEED": 1})
        with self.assertRaises(ReportError):
            self.report().count("n", 1.0)
        with self.assertRaises(KeyError):
            self.report().artifact("not_declared")


if __name__ == "__main__":
    unittest.main()
