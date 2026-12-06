import json
import tempfile
import unittest
from pathlib import Path

from src.common import census
from src.common.run_report import validate


class DateKeyTest(unittest.TestCase):
    def test_formats(self):
        self.assertEqual(census.date_key("20-06-01-13:01:05"), 20200601)  # legacy strftime('%y-%m-%d-...')
        self.assertEqual(census.date_key("2020-06-01 13:00"), 20200601)
        self.assertEqual(census.date_key("Mon Jun 01 12:00:00 +0000 2020"), 20200601)

    def test_not_a_date(self):
        for value in (None, "", 12, "hello", "20-13-01-00", "2020-02-30"):
            self.assertIsNone(census.date_key(value))


class CountRecordsTest(unittest.TestCase):
    RECORDS = [
        {"TW_ID": "1", "TW_Author_ID": "a", "RT_Author_ID": "b", "TW_Date": "20-06-02-10:10:10"},
        {"TW_ID": "1", "TW_Author_ID": "a", "RT_Author_ID": "c", "TW_Date": "20-05-30-10:10:10"},
        {"TW_ID": "2", "TW_Author_ID": "c", "RT_Author_ID": "", "TW_Date": "not a date"},
    ]

    def test_counts(self):
        counts = census.count_records(self.RECORDS, distinct={"users": ("TW_Author_ID", "RT_Author_ID"),
                                                              "tweets": ("TW_ID",)}, date_field="TW_Date")
        self.assertEqual(counts, {"records": 3, "distinct_users": 3, "distinct_tweets": 2,
                                  "undated": 1, "first_date": 20200530, "last_date": 20200602})

    def test_limit(self):
        self.assertEqual(census.count_records(self.RECORDS, limit=2)["records"], 2)

    def test_no_dates_found(self):
        counts = census.count_records([{"d": "x"}], date_field="d")
        self.assertEqual(counts, {"records": 1, "undated": 1})

    def test_counts_fit_a_run_report(self):
        counts = census.count_records(self.RECORDS, distinct={"users": ("TW_Author_ID",)}, date_field="TW_Date")
        report = {"schema": 1, "pipeline": "blm", "notebook_id": "01/01", "commit": "unknown", "dirty": False,
                  "started_utc": "x", "ended_utc": "x", "smoke_test": True, "seed": 1, "params": {},
                  "artifacts": {"read": {}, "written": {}}, "counts": counts, "metrics": {}}
        self.assertEqual(validate(report), [])


class ReadersTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_json_lines_skips_blank_lines(self):
        path = self.dir / "content_data"
        path.write_text(json.dumps({"a": 1}) + "\n\n" + json.dumps({"a": 2}) + "\n")
        self.assertEqual([r["a"] for r in census.read_json_lines(path)], [1, 2])

    def test_csv(self):
        path = self.dir / "network_data.csv"
        path.write_text("RT_ID,TW_ID\n1,2\n3,2\n")
        self.assertEqual(census.csv_columns(path), 2)
        counts = census.count_records(census.read_csv_rows(path), distinct={"tweets": ("TW_ID",)})
        self.assertEqual(counts, {"records": 2, "distinct_tweets": 1})

    def test_json_lines_or_single_document(self):
        lines = self.dir / "a.json"
        lines.write_text('{"a": 1}\n{"a": 2}\n')
        single = self.dir / "b.json"
        single.write_text(json.dumps({"t1": {"a": 1}, "t2": {"a": 2}}, indent=1))
        one_line = self.dir / "c.json"
        one_line.write_text(json.dumps({"t1": 1}))
        self.assertTrue(census.is_json_lines(lines))
        self.assertFalse(census.is_json_lines(single))
        self.assertFalse(census.is_json_lines(one_line))

    def test_count_object(self):
        tweets = {"1": {"TW_ID": "1", "TW_Author_ID": "a", "TW_Date": "Mon Sep 19 10:00:00 +0000 2022"},
                  "2": {"TW_ID": "2", "TW_Author_ID": "a", "TW_Date": "Tue Sep 20 10:00:00 +0000 2022"}}
        self.assertEqual(census.count_object(tweets, distinct={"authors": ("TW_Author_ID",)}, date_field="TW_Date"),
                         {"records": 2, "distinct_authors": 1, "undated": 0, "first_date": 20220919,
                          "last_date": 20220920, "record_kind": 1})
        self.assertEqual(census.count_object({"a": [1, 2]}), {"records": 1, "record_kind": 2})
        self.assertEqual(census.count_object([1, 2, 3]), {"records": 3, "record_kind": 3})
        self.assertEqual(census.count_object({}), {"records": 0})
        self.assertEqual(census.count_object(5), {"records": 1, "record_kind": 3})

    def test_lines_and_gml(self):
        text = self.dir / "stopwords.txt"
        text.write_text("a\n\nb\nc\n")
        self.assertEqual(census.count_lines(text), {"records": 3})
        gml = self.dir / "g.gml"
        gml.write_text("graph [\n  directed 1\n  node [\n    id 0\n  ]\n  node [\n    id 1\n  ]\n  edge [\n    source 0\n    target 1\n  ]\n]\n")
        self.assertEqual(census.count_gml(gml), {"nodes": 2, "edges": 1})

    def test_mapping(self):
        self.assertEqual(census.count_mapping({"t1": [1, 2], "t2": [3]}, value_lengths=True),
                         {"records": 2, "total_values": 3})


if __name__ == "__main__":
    unittest.main()
