"""Aggregate run reports: the evidence for every number, without the data.

A notebook creates a report right after its parameters and writes it as its
last working cell::

    REPORT = RunReport(ENV, "02/01", PARAMS)
    ...
    REPORT.artifact("tweets", rows=len(df))
    REPORT.count("tweets_after_filter", len(kept))
    REPORT.metric("share_retweets", 0.41)
    REPORT_PATH = REPORT.write()

The file lands in the pipeline's ``runs/`` folder on Drive as
``<NN-NN>__<YYYYMMDDTHHMMSSZ>.json`` (the notebook id with ``-`` for ``/``,
since a filename cannot hold a slash).

Validation is strict and happens at :meth:`RunReport.write`, and again when
``tools/pull_runs.py`` brings a report into the repo: values are numbers,
booleans, null or short strings. A string longer than 80 characters is
refused, and so is any run of 15 or more digits, which is what a tweet or
user id (15 to 19 digits) looks like. The error names the offending key.
"""

from __future__ import annotations

import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1
MAX_STRING = 80
ID_DIGITS = 15
_DIGIT_RUN = re.compile(r"\d{%d,}" % ID_DIGITS)
_NOTEBOOK_ID = re.compile(r"^\d{2}/\d{2}$")
_COMMIT = re.compile(r"^([0-9a-f]{40}|unknown)$")
FILENAME = re.compile(r"^(?P<nb>\d{2}-\d{2})__(?P<stamp>\d{8}T\d{6}Z)\.json$")
STAMP_FORMAT = "%Y%m%dT%H%M%SZ"
REQUIRED = ("schema", "pipeline", "notebook_id", "commit", "dirty", "started_utc", "ended_utc",
            "smoke_test", "seed", "params", "artifacts", "counts", "metrics")


class ReportError(ValueError):
    """A run report holds something that is not an aggregate, or is malformed."""


def _check_value(where: str, value: Any, problems: list[str]) -> None:
    if value is None or isinstance(value, bool):
        return
    if isinstance(value, int):
        if len(str(abs(value))) >= ID_DIGITS:
            problems.append(f"{where}: number with {ID_DIGITS}+ digits (looks like an id)")
        return
    if isinstance(value, float):
        if not math.isfinite(value):
            problems.append(f"{where}: not a finite number")
        elif value.is_integer() and abs(value) >= 10 ** (ID_DIGITS - 1):
            problems.append(f"{where}: number with {ID_DIGITS}+ digits (looks like an id)")
        return
    if isinstance(value, str):
        _check_string(where, value, problems)
        return
    if isinstance(value, dict):
        for key, inner in value.items():
            if not isinstance(key, str):
                problems.append(f"{where}: non-string key {key!r}")
                continue
            _check_string(f"{where}.{key} (key)", key, problems)
            _check_value(f"{where}.{key}", inner, problems)
        return
    if isinstance(value, (list, tuple)):
        for index, inner in enumerate(value):
            _check_value(f"{where}[{index}]", inner, problems)
        return
    problems.append(f"{where}: type {type(value).__name__} is not allowed")


def _check_string(where: str, value: str, problems: list[str]) -> None:
    if len(value) > MAX_STRING:
        problems.append(f"{where}: string of {len(value)} characters (limit {MAX_STRING})")
    if _DIGIT_RUN.search(value):
        problems.append(f"{where}: run of {ID_DIGITS}+ digits (looks like an id)")


def validate(report: Any) -> list[str]:
    """Every problem with a report; empty when it is a valid aggregate report."""
    if not isinstance(report, dict):
        return ["a run report must be a JSON object"]
    problems = [f"missing field {name!r}" for name in REQUIRED if name not in report]
    for name, value in report.items():
        if name == "commit":
            # A hex SHA can hold 15 digits in a row by chance, so it gets an exact check instead.
            if not (isinstance(value, str) and _COMMIT.match(value)):
                problems.append(f"commit: {str(value)[:50]!r} is not a 40-character commit hash or 'unknown'")
            continue
        _check_value(name, value, problems)
    if problems:
        return problems
    if report["schema"] != SCHEMA_VERSION:
        problems.append(f"schema: {report['schema']!r}, expected {SCHEMA_VERSION}")
    if not (isinstance(report["notebook_id"], str) and _NOTEBOOK_ID.match(report["notebook_id"])):
        problems.append(f"notebook_id: {report['notebook_id']!r} is not like '02/01'")
    for name in ("dirty", "smoke_test"):
        if not isinstance(report[name], bool):
            problems.append(f"{name}: must be true or false")
    for name in ("params", "counts", "metrics", "artifacts"):
        if not isinstance(report[name], dict):
            problems.append(f"{name}: must be an object")
    if isinstance(report.get("artifacts"), dict):
        for role in ("read", "written"):
            if not isinstance(report["artifacts"].get(role), dict):
                problems.append(f"artifacts.{role}: must be an object")
    if isinstance(report.get("counts"), dict):
        for key, n in report["counts"].items():
            if isinstance(n, bool) or not isinstance(n, int):
                problems.append(f"counts.{key}: must be an integer")
    return problems


def filename(notebook_id: str, stamp: str) -> str:
    return f"{notebook_id.replace('/', '-')}__{stamp}.json"


def dumps(report: dict) -> str:
    return json.dumps(report, indent=1, sort_keys=True) + "\n"


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


class RunReport:
    """The aggregate record of one notebook run."""

    def __init__(self, env: Any, notebook_id: str, params: dict) -> None:
        if not _NOTEBOOK_ID.match(notebook_id):
            raise ReportError(f"notebook_id {notebook_id!r} is not like '02/01'")
        for name in ("SMOKE_TEST", "SEED"):
            if name not in params:
                raise ReportError(f"params must include {name}")
        self.env = env
        self.notebook_id = notebook_id
        self.params = dict(params)
        self.started = _now()
        self.counts: dict[str, int] = {}
        self.metrics: dict[str, float] = {}
        self.artifacts: dict[str, dict] = {"read": {}, "written": {}}

    def count(self, key: str, n: int) -> None:
        if isinstance(n, bool) or not isinstance(n, int):
            raise ReportError(f"count {key!r}: {n!r} is not an integer")
        self.counts[key] = n

    def metric(self, key: str, x: float) -> None:
        if isinstance(x, bool) or not isinstance(x, (int, float)):
            raise ReportError(f"metric {key!r}: {x!r} is not a number")
        self.metrics[key] = x

    def artifact(self, key: str, rows: int | None = None, bytes: int | None = None) -> None:
        """Record a registry file this run read or wrote.

        It counts as written when the registry names this notebook as its
        writer, and as read otherwise.
        """
        declared = self.env.registry.artifact(key)
        role = "written" if declared.written_by == self.notebook_id else "read"
        entry = {}
        if rows is not None:
            entry["rows"] = rows
        if bytes is not None:
            entry["bytes"] = bytes
        self.artifacts[role][key] = entry

    def as_dict(self, ended: datetime) -> dict:
        return {
            "schema": SCHEMA_VERSION,
            "pipeline": self.env.pipeline,
            "notebook_id": self.notebook_id,
            "commit": self.env.commit,
            "dirty": self.env.dirty,
            "started_utc": self.started.isoformat(),
            "ended_utc": ended.isoformat(),
            "smoke_test": bool(self.params["SMOKE_TEST"]),
            "seed": self.params["SEED"],
            "params": self.params,
            "artifacts": self.artifacts,
            "counts": self.counts,
            "metrics": self.metrics,
        }

    def write(self) -> Path:
        """Validate, save to the pipeline's runs/ folder, and return the path."""
        ended = _now()
        report = self.as_dict(ended)
        problems = validate(report)
        if problems:
            raise ReportError("run report refused:\n  " + "\n  ".join(problems))
        runs = self.env.registry.path("runs")
        runs.mkdir(parents=True, exist_ok=True)
        path = runs / filename(self.notebook_id, ended.strftime(STAMP_FORMAT))
        if path.exists():
            raise ReportError(f"{path} already exists; wait a second and write again")
        path.write_text(dumps(report))
        return path
