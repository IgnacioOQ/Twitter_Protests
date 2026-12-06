"""The three lists of a pipeline's inputs name the same files.

Each selected input is named in three places: the registry
(src/<pipeline>/paths.py, kind "input"), the copy list in the pipeline
document, and the table in docs/DATA_GOVERNANCE.md. Ignacio copies from the
second; notebooks resolve through the first; the third records the terms.
If they drift, a notebook asks for a file that was never copied, or a file
is copied that no row of governance covers.
"""

import importlib
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
GOVERNANCE = REPO_ROOT / "docs" / "DATA_GOVERNANCE.md"
PIPELINES = {"blm": "BLM", "wlf": "WLF"}


def table_rows(lines):
    """The cells of each body row of the markdown tables among *lines*."""
    rows = []
    for line in lines:
        if not line.startswith("|") or set(line) <= set("|:- "):
            continue
        rows.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    return rows


def unquote(cell):
    return cell.strip().strip("`")


def section(text, heading):
    """The lines under ``## heading``, up to the next ``## `` heading."""
    lines = text.splitlines()
    start = lines.index(f"## {heading}") + 1
    end = next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))
    return lines[start:end]


def registry_inputs(pipeline):
    paths = importlib.import_module(f"src.{pipeline}.paths")
    return {a.key: a.path for a in paths.ARTIFACTS if a.kind == "input"}


def copy_list(pipeline):
    """Registry key -> destination path, from the pipeline document's copy list."""
    doc = REPO_ROOT / pipeline / f"{pipeline.upper()}_PIPELINE.md"
    rows = table_rows(section(doc.read_text(), "Copy list"))
    return {unquote(key): unquote(dest) for key, _legacy, dest in rows if key != "Registry key"}


def governance_keys(label):
    rows = table_rows(section(GOVERNANCE.read_text(), "Where the data the project uses lives"))
    header = next(row for row in rows if row[0] == "Dataset")
    pipeline_col, key_col = header.index("Pipeline"), header.index("Registry key in the new folder")
    return [unquote(row[key_col]) for row in rows if row is not header and row[pipeline_col] == label]


class InputListsAgreeTest(unittest.TestCase):
    def test_same_files_in_registry_copy_list_and_governance(self):
        for pipeline, label in PIPELINES.items():
            with self.subTest(pipeline=pipeline):
                registry = registry_inputs(pipeline)
                copies = copy_list(pipeline)
                governance = governance_keys(label)
                self.assertTrue(registry, "the registry declares no inputs")
                self.assertEqual(len(governance), len(set(governance)), "a governance row is repeated")
                self.assertEqual(set(copies), set(registry), "copy list and registry keys differ")
                self.assertEqual(set(governance), set(registry), "governance rows and registry keys differ")
                for key, path in registry.items():
                    self.assertEqual(copies[key], path, f"{key}: copy-list destination is not the registry path")


if __name__ == "__main__":
    unittest.main()
