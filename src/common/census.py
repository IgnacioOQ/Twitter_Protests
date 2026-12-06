"""Count what an input file holds, for a pipeline's input census.

Shared by both pipelines; which fields to count is the pipeline's choice and is
passed in. Every function returns counts only: number of records, numbers of
distinct values, and a date range as ``YYYYMMDD`` integers. No value from the
data is returned, so the result can go straight into a run report.

Text formats are streamed one record at a time, so a file larger than memory
can be counted. A pickle can only be loaded whole; :func:`count_mapping` counts
an object already loaded.
"""

from __future__ import annotations

import csv
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable, Iterator, Mapping

# Dates as the legacy code wrote them: "20-06-01-...", "2020-06-01...", or
# Twitter's "Mon Jun 01 12:00:00 +0000 2020".
_ISO = re.compile(r"^(\d{4})-(\d{2})-(\d{2})")
_SHORT = re.compile(r"^(\d{2})-(\d{2})-(\d{2})(?:\D|$)")
_TWITTER = "%a %b %d %H:%M:%S %z %Y"


def date_key(value: Any) -> int | None:
    """The date in *value* as ``YYYYMMDD``, or None when it is not a recognised date."""
    if not isinstance(value, str):
        return None
    for pattern, century in ((_ISO, ""), (_SHORT, "20")):
        match = pattern.match(value)
        if match:
            year, month, day = match.groups()
            try:
                return int(datetime(int(century + year), int(month), int(day)).strftime("%Y%m%d"))
            except ValueError:
                return None
    try:
        return int(datetime.strptime(value, _TWITTER).strftime("%Y%m%d"))
    except ValueError:
        return None


def read_json_lines(path: Path) -> Iterator[dict]:
    """One record per non-empty line."""
    with open(path, "rb") as handle:
        for line in handle:
            if line.strip():
                yield json.loads(line)


def read_csv_rows(path: Path) -> Iterator[dict]:
    """One dict per data row, keyed by the header."""
    with open(path, newline="", encoding="utf-8", errors="replace") as handle:
        yield from csv.DictReader(handle)


def csv_columns(path: Path) -> int:
    with open(path, newline="", encoding="utf-8", errors="replace") as handle:
        return len(next(csv.reader(handle), []))


def count_records(records: Iterable[Mapping], *, distinct: Mapping[str, tuple[str, ...]] | None = None,
                  date_field: str | None = None, limit: int | None = None) -> dict[str, int]:
    """Counts over *records*, stopping after *limit* records when it is given.

    ``distinct`` maps a name to the fields whose values are pooled: ``{"users":
    ("TW_Author_ID", "RT_Author_ID")}`` counts the users appearing in either
    field. A record without the field, or with an empty value, adds nothing.
    """
    distinct = dict(distinct or {})
    seen: dict[str, set] = {name: set() for name in distinct}
    records_n = undated = 0
    first = last = None
    for record in records:
        if limit is not None and records_n >= limit:
            break
        records_n += 1
        for name, fields in distinct.items():
            for field in fields:
                value = record.get(field)
                if value not in (None, ""):
                    seen[name].add(str(value))
        if date_field is not None:
            day = date_key(record.get(date_field))
            if day is None:
                undated += 1
            else:
                first = day if first is None or day < first else first
                last = day if last is None or day > last else last
    counts = {"records": records_n}
    counts.update({f"distinct_{name}": len(values) for name, values in seen.items()})
    if date_field is not None:
        counts.update({"undated": undated})
        if first is not None:
            counts.update({"first_date": first, "last_date": last})
    return counts


def count_mapping(obj: Mapping, *, value_lengths: bool = False) -> dict[str, int]:
    """Counts over a loaded dictionary: its keys, and optionally the total length of its values."""
    counts = {"records": len(obj)}
    if value_lengths:
        counts["total_values"] = sum(len(value) for value in obj.values())
    return counts


def is_json_lines(path: Path) -> bool:
    """True when the file holds one JSON value per line, False when it is a single JSON document."""
    with open(path, "rb") as handle:
        lines = (line for line in handle if line.strip())
        first, second = next(lines, None), next(lines, None)
    if first is None or second is None:
        return False
    try:
        json.loads(first)
        json.loads(second)
    except ValueError:
        return False
    return True


def count_object(obj: Any, *, distinct: Mapping[str, tuple[str, ...]] | None = None,
                 date_field: str | None = None) -> dict[str, int]:
    """Counts over a loaded JSON document or pickle.

    ``records`` is its length. When its values (a dict) or items (a list) are
    records themselves, the distinct-value and date counts of
    :func:`count_records` are added; otherwise ``record_kind`` says what they are
    (1 records, 2 lists, 3 other).
    """
    if not hasattr(obj, "__len__"):
        return {"records": 1, "record_kind": 3}
    values = list(obj.values()) if isinstance(obj, Mapping) else obj if isinstance(obj, list) else None
    counts = {"records": len(obj)}
    if values is None or not values:
        return counts
    first = values[0]
    if isinstance(first, Mapping):
        inner = count_records(values, distinct=distinct, date_field=date_field)
        inner.pop("records")
        counts.update(inner)
        counts["record_kind"] = 1
    else:
        counts["record_kind"] = 2 if isinstance(first, (list, tuple)) else 3
    return counts


def count_lines(path: Path) -> dict[str, int]:
    """Non-empty lines of a text file."""
    with open(path, "rb") as handle:
        return {"records": sum(1 for line in handle if line.strip())}


def count_gml(path: Path) -> dict[str, int]:
    """Nodes and edges of a GML graph, counted without loading it."""
    nodes = edges = 0
    with open(path, "rb") as handle:
        for line in handle:
            token = line.strip()
            if token in (b"node [", b"node"):
                nodes += 1
            elif token in (b"edge [", b"edge"):
                edges += 1
    return {"nodes": nodes, "edges": edges}
