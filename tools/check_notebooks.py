"""Check notebooks against the template and the repo's rules.

    python tools/check_notebooks.py                  # every tracked notebook
    python tools/check_notebooks.py path.ipynb ...   # the given notebooks

Exits 1 if any notebook:
  - has outputs or execution counts;
  - has a bootstrap cell (first code cell) that differs from the template,
    or a second code cell that is not the setup call;
  - lacks a required level-one section, or has them out of order;
  - does not start the run report with its own notebook id, or never writes it;
  - breaks the Colab cell shape (nbformat_minor 0, a metadata dict with a
    unique id on every cell, no top-level id);
  - contains a literal Drive mount path or "My Drive";
  - carries Colab provenance (it holds the Drive file id of the copy it was
    saved from) or any Drive file id in its metadata;
  - imports the other pipeline's package.
Passes when there are no notebooks to check.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools import notebooks as nbt  # noqa: E402

DRIVE_LITERALS = ("/content/drive", "My Drive", "MyDrive")


def pipeline_of(path: Path, repo_root: Path = REPO_ROOT) -> str | None:
    """The pipeline a notebook belongs to by location, if it sits under blm/ or wlf/."""
    try:
        first = path.resolve().relative_to(repo_root.resolve()).parts[0]
    except ValueError:
        return None
    return first if first in nbt.PIPELINES else None


def notebook_id_of(path: Path, repo_root: Path = REPO_ROOT) -> str | None:
    """The notebook id from a location like <pipeline>/notebooks/02_census/01_x.ipynb."""
    if pipeline_of(path, repo_root) is None:
        return None
    try:
        return nbt.notebook_id(path.parent.name, path.stem)
    except ValueError:
        return None


def check_notebook(path: Path, repo_root: Path = REPO_ROOT) -> list[str]:
    """Every problem found in one notebook; empty when it passes."""
    try:
        nb = nbt.read(path)
    except (OSError, json.JSONDecodeError) as error:
        return [f"cannot be read as JSON: {error}"]
    problems: list[str] = []
    cells = nb.get("cells", [])

    # Colab cell shape.
    if nb.get("nbformat") != 4 or nb.get("nbformat_minor") != 0:
        problems.append(f"nbformat {nb.get('nbformat')}.{nb.get('nbformat_minor')}, expected 4.0 (Colab flavour)")
    ids: list[str] = []
    for index, cell in enumerate(cells):
        metadata = cell.get("metadata")
        if not isinstance(metadata, dict):
            problems.append(f"cell {index} has no metadata dict (Colab cannot load the notebook)")
            continue
        if not metadata.get("id"):
            problems.append(f"cell {index} has no metadata.id")
        else:
            ids.append(metadata["id"])
        if "id" in cell:
            problems.append(f"cell {index} has a top-level id (Colab flavour keeps it at metadata.id)")
    duplicates = sorted({i for i in ids if ids.count(i) > 1})
    if duplicates:
        problems.append(f"duplicate cell ids: {duplicates}")

    # Outputs.
    for index, cell in enumerate(cells):
        if cell.get("cell_type") != "code":
            continue
        if cell.get("outputs"):
            problems.append(f"cell {index} has outputs")
        if cell.get("execution_count") is not None:
            problems.append(f"cell {index} has an execution count")

    # Bootstrap and setup call.
    sources = nbt.code_sources(nb)
    declared = None
    if not sources or sources[0] != nbt.BOOTSTRAP:
        problems.append("the bootstrap cell (first code cell) differs from the template in tools/notebooks.py")
    if len(sources) < 2 or not nbt.ENV_CELL_RE.match(sources[1]):
        problems.append('the second code cell is not `ENV = setup("<pipeline>", RUNNING_LOCALLY)` as in the template')
    else:
        declared = nbt.ENV_CELL_RE.match(sources[1])["pipeline"]
    located = pipeline_of(path, repo_root)
    if declared and located and declared != located:
        problems.append(f"sits under {located}/ but calls setup({declared!r})")
    pipeline = located or declared

    # Sections.
    headings = [text for text, _ in nbt.h1_headings(nb)][1:]
    present = [s for s in nbt.SECTIONS if s in headings]
    missing = [s for s in nbt.SECTIONS if s not in headings]
    if missing:
        problems.append(f"missing level-one sections: {missing}")
    if [h for h in headings if h in nbt.SECTIONS] != present:
        problems.append(f"sections out of order; expected {list(nbt.SECTIONS)}")
    starts = [m for m in (nbt.REPORT_START_RE.search(s) for s in sources) if m]
    if not starts:
        problems.append('no `REPORT = RunReport(ENV, "NN/NN", PARAMS)` cell')
    elif notebook_id_of(path, repo_root) and starts[0]["nb_id"] != notebook_id_of(path, repo_root):
        problems.append(f"RunReport is given id {starts[0]['nb_id']!r} "
                        f"but the notebook's location gives {notebook_id_of(path, repo_root)!r}")
    if not any("REPORT.write()" in s for s in sources):
        problems.append("no `REPORT.write()` cell")

    # Literal Drive paths, anywhere.
    for index, cell in enumerate(cells):
        text = nbt.source_text(cell)
        for literal in DRIVE_LITERALS:
            if literal in text:
                problems.append(f"cell {index} contains the literal {literal!r}; take paths from the registry")

    # Drive file ids in metadata. Colab records the Drive copy a notebook was
    # saved from in metadata.colab.provenance; the output filter keeps it.
    if (nb.get("metadata", {}).get("colab") or {}).get("provenance"):
        problems.append("notebook metadata carries Colab provenance (a Drive file id); "
                        "run tools/normalize_notebook.py")
    meta_text = json.dumps([nb.get("metadata", {})] + [c.get("metadata", {}) for c in cells])
    if re.search(r'"(file_?id|fileId|drive_?id)"', meta_text, re.IGNORECASE):
        problems.append("metadata holds a Drive file id key; run tools/normalize_notebook.py")

    # The other pipeline.
    if pipeline:
        other = next(p for p in nbt.PIPELINES if p != pipeline)
        pattern = re.compile(rf"\bsrc\.{other}\b|\bfrom\s+src\s+import\s+(?:[\w\s,()]*\b)?{other}\b")
        for index, source in enumerate(sources):
            if pattern.search(source):
                problems.append(f"code cell {index} imports src.{other} from a {pipeline} notebook")
    return problems


def tracked_notebooks(repo_root: Path = REPO_ROOT) -> list[Path]:
    out = subprocess.run(["git", "ls-files", "-z", "--", "*.ipynb"], cwd=repo_root,
                         capture_output=True, text=True, check=True).stdout
    return [repo_root / p for p in out.split("\0") if p]


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    paths = [Path(p) for p in argv] if argv else tracked_notebooks()
    if not paths:
        print("check_notebooks: no notebooks to check")
        return 0
    failed = 0
    for path in paths:
        problems = check_notebook(path)
        if problems:
            failed += 1
            print(f"FAIL {path}")
            for problem in problems:
                print(f"     - {problem}")
        else:
            print(f"ok   {path}")
    print(f"check_notebooks: {len(paths) - failed}/{len(paths)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
