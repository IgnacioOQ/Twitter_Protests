"""Bring run reports from a folder into results/<pipeline>/runs/.

    python tools/pull_runs.py <pipeline> [source folder]     # default source: _local/inbox/

Each JSON file in the source folder (searched recursively) is validated
against the run-report schema in src/common/run_report.py. A report that
fails or is badly named is refused and not copied; one for the other
pipeline is left where it is. A valid new report is copied once; one already present is skipped.
For each report copied, every count is printed beside the count in the
previous report from the same notebook.

Exits 1 if any report was refused.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.common import run_report  # noqa: E402

PIPELINES = ("blm", "wlf")


def check_file(path: Path, pipeline: str) -> tuple[dict | None, list[str]]:
    """The report and its problems; the report is None when it cannot be used."""
    name = run_report.FILENAME.match(path.name)
    if not name:
        return None, [f"filename does not match <NN-NN>__<YYYYMMDDTHHMMSSZ>.json"]
    try:
        report = json.loads(path.read_text())
    except (OSError, json.JSONDecodeError) as error:
        return None, [f"not readable JSON: {error}"]
    problems = run_report.validate(report)
    if problems:
        return None, problems
    if report["notebook_id"].replace("/", "-") != name["nb"]:
        return None, [f"filename says notebook {name['nb']} but the report says {report['notebook_id']}"]
    return report, []


def previous_report(runs: Path, notebook_id: str, before: str) -> dict | None:
    """The latest report in runs/ from the same notebook, older than filename ``before``."""
    prefix = notebook_id.replace("/", "-") + "__"
    older = sorted(p for p in runs.glob(prefix + "*.json") if p.name < before)
    return json.loads(older[-1].read_text()) if older else None


def count_changes(previous: dict | None, current: dict) -> list[str]:
    before = (previous or {}).get("counts", {})
    lines = []
    for key in sorted(set(before) | set(current["counts"])):
        old, new = before.get(key), current["counts"].get(key)
        if old is None:
            lines.append(f"    {key}: {new} (new)")
        elif new is None:
            lines.append(f"    {key}: gone (was {old})")
        else:
            lines.append(f"    {key}: {old} -> {new} ({new - old:+d})")
    return lines


def pull(pipeline: str, source: Path, repo_root: Path = REPO_ROOT, out=print) -> int:
    runs = repo_root / "results" / pipeline / "runs"
    runs.mkdir(parents=True, exist_ok=True)
    refused = copied = skipped = 0
    for path in sorted(source.rglob("*.json")):
        report, problems = check_file(path, pipeline)
        if problems:
            refused += 1
            out(f"REFUSED {path.name}")
            for problem in problems:
                out(f"    {problem}")
            continue
        if report["pipeline"] != pipeline:
            out(f"left    {path.name} (pipeline {report['pipeline']})")
            continue
        target = runs / path.name
        if target.exists():
            skipped += 1
            if target.read_bytes() != path.read_bytes():
                out(f"CONFLICT {path.name}: a different report with this name is already in {runs}")
                refused += 1
            continue
        previous = previous_report(runs, report["notebook_id"], path.name)
        shutil.copyfile(path, target)
        copied += 1
        flags = [] if not report["dirty"] else ["DIRTY"]
        flags += ["smoke test"] if report["smoke_test"] else ["full run"]
        out(f"copied  {path.name}  commit {report['commit'][:12]}  {', '.join(flags)}")
        out("\n".join(count_changes(previous, report)) or "    (no counts)")
    out(f"pull_runs {pipeline}: {copied} copied, {skipped} already present, {refused} refused")
    return 1 if refused else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pipeline", choices=PIPELINES)
    parser.add_argument("source", type=Path, nargs="?", default=REPO_ROOT / "_local" / "inbox")
    args = parser.parse_args(argv)
    if not args.source.is_dir():
        print(f"error: {args.source} is not a folder", file=sys.stderr)
        return 1
    return pull(args.pipeline, args.source)


if __name__ == "__main__":
    sys.exit(main())
