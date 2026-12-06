"""The notebook template, and the helpers the notebook tools share.

Every notebook in both pipelines is built from :func:`build_notebook`. The
cell builders are ported from twitter_ai's ``notebooks/create_notebook.py``;
the structural checks from its ``analyze_notebooks.py``.

Notebooks are Colab flavour: ``nbformat_minor`` 0, each cell's id inside its
``metadata`` (no top-level ``id``), and every cell with a ``metadata`` dict,
because Colab's loader crashes on a cell without one. Sections are level-one
headings so each folds in Colab; all but the title start collapsed.

Serialization matches ``nbformat.write`` (indent 1, sorted keys), which is
also what the nbstripout filter writes, so a clean notebook does not change
when it is staged.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

PIPELINES = ("blm", "wlf")
GITHUB_REPO = "IgnacioOQ/Twitter_Protests"

# Level-one sections after the title, in order. The checker requires them.
SECTIONS = ("Setup", "Parameters", "Load", "Compute", "Save", "Run report", "Teardown")

# The run report: started after the parameters, written as the last working cell.
REPORT_START_CELL = '''\
# Started now; Load, Compute and Save record into it; written in the Run report section.
REPORT = RunReport(ENV, "{nb_id}", PARAMS)'''
REPORT_START_RE = re.compile(r'^REPORT = RunReport\(ENV, "(?P<nb_id>\d{2}/\d{2})", PARAMS\)$', re.MULTILINE)

REPORT_WRITE_CELL = '''\
# Record what was read and written, and the key numbers, before this cell:
#   REPORT.artifact("<key>", rows=...)   REPORT.count("<name>", n)   REPORT.metric("<name>", x)
REPORT_PATH = REPORT.write()
print("run report written:", REPORT_PATH.name)'''

# Cell 1, identical in every notebook. tools/check_notebooks.py compares it byte for byte.
BOOTSTRAP = f'''\
# Bootstrap: identical in every notebook; tools/check_notebooks.py enforces it.
# RUNNING_LOCALLY: True on a local kernel inside the repo, False on Colab.
# REPO_REF: the branch or commit Colab clones.
import os
import shutil
import subprocess
import sys
from pathlib import Path

RUNNING_LOCALLY = False
REPO_REF = "main"

if RUNNING_LOCALLY:
    _repo = next(p for p in (Path.cwd(), *Path.cwd().parents) if (p / "src" / "common").is_dir())
else:
    _repo = Path("/content/Twitter_Protests")
    os.chdir("/content")  # a second Run all starts inside the clone it is about to delete
    if _repo.exists():
        shutil.rmtree(_repo)
    _clone = subprocess.run(
        ["git", "clone", "--quiet", "https://github.com/{GITHUB_REPO}.git", str(_repo)],
        capture_output=True, text=True,
    )
    if _clone.returncode != 0:
        raise RuntimeError("git clone failed: " + _clone.stderr)
    _checkout = subprocess.run(["git", "-C", str(_repo), "checkout", "--quiet", REPO_REF],
                               capture_output=True, text=True)
    if _checkout.returncode != 0:
        raise RuntimeError("git checkout " + REPO_REF + " failed: " + _checkout.stderr)

os.chdir(_repo)
if str(_repo) not in sys.path:
    sys.path.insert(0, str(_repo))
print("repo", _repo, "| ref", "local" if RUNNING_LOCALLY else REPO_REF)'''

ENV_CELL = '''\
from src.common.env import setup

ENV = setup("{pipeline}", RUNNING_LOCALLY)'''
ENV_CELL_RE = re.compile(r'^from src\.common\.env import setup\n\nENV = setup\("(?P<pipeline>blm|wlf)", RUNNING_LOCALLY\)$')

PIP_CELL = '''\
# Packages Colab lacks, installed on Colab only. Leave the list empty if none are needed.
PIP_PACKAGES = []
if PIP_PACKAGES and not RUNNING_LOCALLY:
    subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", *PIP_PACKAGES], check=True)'''

IMPORTS_CELL = '''\
# Third-party imports, one per line.
import numpy as np
import pandas as pd'''

SRC_CELL = '''\
# Project imports: src.common and src.{pipeline} only, never the other pipeline.
from src.common.artifacts import ArtifactMissing
from src.common.run_report import RunReport'''

PARAMS_CELL = '''\
SMOKE_TEST = True       # True: process SMOKE_TEST_N rows only
SMOKE_TEST_N = 1000
SEED = 42
# This notebook's own knobs go here, and into PARAMS so the run report records them.
PARAMS = {"SMOKE_TEST": SMOKE_TEST, "SMOKE_TEST_N": SMOKE_TEST_N, "SEED": SEED}'''

LOAD_CELL = '''\
# Every path comes from the registry: ENV.registry.require("<key>") for inputs.
# Assert on what was loaded (rows, columns, no nulls in key columns).'''

COMPUTE_CELL = '''\
# The work. Heavy logic lives in src/, not here.'''

SAVE_CELL = '''\
# Write every output to ENV.registry.path("<key>"); declare new keys in src/{pipeline}/paths.py first.'''

TEARDOWN_CELL = '''\
AUTO_DISCONNECT = False   # True only for an unattended run you will not need to debug
if AUTO_DISCONNECT and not RUNNING_LOCALLY:
    from google.colab import runtime
    runtime.unassign()'''

NOTEBOOK_NAME_RE = re.compile(r"^(?P<num>\d{2})_[a-z0-9_]+$")


# ── Cell builders (ported from twitter_ai) ─────────────────────────────────────

def make_source(text: str) -> list[str]:
    """A multi-line string as the list-of-lines form .ipynb uses."""
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    return [line + "\n" for line in lines[:-1]] + ([lines[-1]] if lines else [])


def source_text(cell: dict) -> str:
    source = cell.get("source", "")
    return "".join(source) if isinstance(source, list) else source


def md(cell_id: str, text: str, collapsed: bool = False) -> dict:
    metadata = {"id": cell_id}
    if collapsed:
        metadata["jp-MarkdownHeadingCollapsed"] = True
    return {"cell_type": "markdown", "metadata": metadata, "source": make_source(text)}


def code(cell_id: str, text: str) -> dict:
    return {"cell_type": "code", "execution_count": None, "metadata": {"id": cell_id},
            "outputs": [], "source": make_source(text)}


# ── The template ───────────────────────────────────────────────────────────────

def notebook_id(stage_folder: str, name: str) -> str:
    """'02_census', '01_daily_counts' -> '02/01'."""
    stage, notebook = NOTEBOOK_NAME_RE.match(stage_folder), NOTEBOOK_NAME_RE.match(name)
    if not stage or not notebook:
        raise ValueError(f"stage folder and name must look like 'NN_words': got {stage_folder!r}, {name!r}")
    return f"{stage['num']}/{notebook['num']}"


def notebook_metadata(section_ids: list[str]) -> dict:
    return {
        "colab": {"provenance": [], "toc_visible": True, "collapsed_sections": list(section_ids)},
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python"},
    }


def build_notebook(pipeline: str, stage_folder: str, name: str) -> dict:
    if pipeline not in PIPELINES:
        raise ValueError(f"pipeline must be one of {PIPELINES}, got {pipeline!r}")
    nb_id = notebook_id(stage_folder, name)
    title = (
        f"# {pipeline.upper()} {nb_id}: {name[3:].replace('_', ' ')}\n\n"
        f"**Purpose.** <<< one paragraph: what this notebook produces >>>\n\n"
        f"**Inputs** (registry keys): <<< none >>>\n\n"
        f"**Outputs** (registry keys): <<< none >>>\n\n"
        f"Notebook id `{nb_id}`. Built from the template in `tools/notebooks.py`; see `docs/NOTEBOOK_SETUP.md`."
    )

    def sid(section: str) -> str:
        return "sec-" + section.lower().replace(" ", "-")

    cells = [
        md("title", title),
        md(sid("Setup"), "# Setup", collapsed=True),
        code("setup-bootstrap", BOOTSTRAP),
        code("setup-env", ENV_CELL.format(pipeline=pipeline)),
        code("setup-pip", PIP_CELL),
        code("setup-imports", IMPORTS_CELL),
        code("setup-src", SRC_CELL.format(pipeline=pipeline)),
        md(sid("Parameters"), "# Parameters", collapsed=True),
        code("parameters", PARAMS_CELL),
        code("report-start", REPORT_START_CELL.format(nb_id=nb_id)),
        md(sid("Load"), "# Load", collapsed=True),
        code("load", LOAD_CELL),
        md(sid("Compute"), "# Compute", collapsed=True),
        code("compute", COMPUTE_CELL),
        md(sid("Save"), "# Save", collapsed=True),
        code("save", SAVE_CELL.format(pipeline=pipeline)),
        md(sid("Run report"), "# Run report\n\nAggregates only: counts, metrics, parameters, registry keys.", collapsed=True),
        code("run-report", REPORT_WRITE_CELL),
        md(sid("Teardown"), "# Teardown", collapsed=True),
        code("teardown", TEARDOWN_CELL),
    ]
    return {"cells": cells, "metadata": notebook_metadata([sid(s) for s in SECTIONS]),
            "nbformat": 4, "nbformat_minor": 0}


# ── Serialization ──────────────────────────────────────────────────────────────

def dumps(nb: dict) -> str:
    """The repo's serialization, the same as nbformat.write and nbstripout."""
    return json.dumps(nb, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def write(nb: dict, path: Path) -> None:
    """Write a notebook and load it back, so malformed JSON fails here and not in Colab."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(dumps(nb), encoding="utf-8")
    json.loads(path.read_text(encoding="utf-8"))


def read(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def code_sources(nb: dict) -> list[str]:
    return [source_text(c) for c in nb.get("cells", []) if c.get("cell_type") == "code"]


def h1_headings(nb: dict) -> list[tuple[str, str | None]]:
    """(heading text, cell id) for every markdown cell whose first heading is level one."""
    found = []
    for cell in nb.get("cells", []):
        if cell.get("cell_type") != "markdown":
            continue
        for line in source_text(cell).split("\n"):
            stripped = line.strip()
            if stripped.startswith("#"):
                if stripped.startswith("# "):
                    found.append((stripped[2:].strip(), (cell.get("metadata") or {}).get("id")))
                break
    return found
