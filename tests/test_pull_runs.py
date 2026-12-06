import json
import tempfile
import unittest
from pathlib import Path

from src.common import run_report
from tests.test_run_report import valid_report
from tools import pull_runs


class PullRunsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.repo, self.inbox = base / "repo", base / "inbox"
        self.inbox.mkdir()
        self.runs = self.repo / "results" / "blm" / "runs"
        self.lines = []

    def tearDown(self):
        self.tmp.cleanup()

    def drop(self, report, stamp="20261205T100000Z", name=None):
        path = self.inbox / (name or run_report.filename(report["notebook_id"], stamp))
        path.write_text(run_report.dumps(report))
        return path

    def pull(self):
        self.lines = []
        return pull_runs.pull("blm", self.inbox, repo_root=self.repo, out=self.lines.append)

    def test_invalid_report_refused_and_not_copied(self):
        self.drop(valid_report(counts={"tweet_id": 1234567890123456789}))
        self.assertEqual(self.pull(), 1)
        self.assertEqual(list(self.runs.iterdir()), [])
        self.assertTrue(any(line.startswith("REFUSED") for line in self.lines))
        self.assertTrue(any("counts.tweet_id" in line for line in self.lines))

    def test_bad_filename_refused(self):
        self.drop(valid_report(), name="report.json")
        self.assertEqual(self.pull(), 1)
        self.assertEqual(list(self.runs.iterdir()), [])

    def test_valid_report_copied_once(self):
        source = self.drop(valid_report())
        self.assertEqual(self.pull(), 0)
        self.assertEqual([p.name for p in self.runs.iterdir()], [source.name])
        self.assertEqual(self.pull(), 0)
        self.assertEqual(len(list(self.runs.iterdir())), 1)
        self.assertIn("1 already present", self.lines[-1])

    def test_count_changes_printed(self):
        self.drop(valid_report(counts={"tweets": 10, "authors": 4}), stamp="20261205T100000Z")
        self.pull()
        self.drop(valid_report(counts={"tweets": 12, "hashtags": 3}), stamp="20261205T110000Z")
        self.assertEqual(self.pull(), 0)
        text = "\n".join(self.lines)
        self.assertIn("tweets: 10 -> 12 (+2)", text)
        self.assertIn("hashtags: 3 (new)", text)
        self.assertIn("authors: gone (was 4)", text)

    def test_other_pipeline_left_in_place(self):
        self.drop(valid_report(pipeline="wlf"))
        self.assertEqual(self.pull(), 0)
        self.assertEqual(list(self.runs.iterdir()), [])
        self.assertTrue(any(line.startswith("left") for line in self.lines))
        self.assertEqual(len(list(self.inbox.iterdir())), 1)


if __name__ == "__main__":
    unittest.main()
