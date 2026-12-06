"""Turn a notebook downloaded from Colab after a run into its commit form.

    python tools/normalize_notebook.py <executed.ipynb> <target.ipynb>

- clears outputs and execution counts;
- keeps only the cell metadata the repo uses (``id``, the JupyterLab fold
  flag, ``tags``), dropping ``colab``, ``outputId`` and ``executionInfo``
  (which carries the Colab user's name);
- restores the notebook-level metadata from the target if it exists, else
  from the template;
- writes the repo's serialization;
- asserts that the ordered code-cell sources are unchanged.

The executed copy itself belongs on Drive or in ``_local/``, never in git.
"""

from __future__ import annotations

import argparse
import copy
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools import notebooks as nbt  # noqa: E402

KEEP_CELL_METADATA = ("id", "jp-MarkdownHeadingCollapsed", "tags")


def normalize(executed: dict, target: dict | None = None) -> dict:
    nb = copy.deepcopy(executed)
    for cell in nb.get("cells", []):
        cell.pop("id", None)
        metadata = cell.get("metadata") or {}
        cell["metadata"] = {k: metadata[k] for k in KEEP_CELL_METADATA if k in metadata}
        cell["source"] = nbt.make_source(nbt.source_text(cell))
        if cell.get("cell_type") == "code":
            cell["outputs"] = []
            cell["execution_count"] = None
        else:
            cell.pop("outputs", None)
            cell.pop("execution_count", None)
    if target is not None:
        nb["metadata"] = copy.deepcopy(target.get("metadata", {}))
    else:
        sections = [cid for text, cid in nbt.h1_headings(nb)[1:] if cid]
        nb["metadata"] = nbt.notebook_metadata(sections)
    nb["nbformat"], nb["nbformat_minor"] = 4, 0

    before, after = nbt.code_sources(executed), nbt.code_sources(nb)
    assert before == after, "normalization changed code-cell sources; refusing to write"
    return nb


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("executed", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args(argv)
    target = nbt.read(args.target) if args.target.exists() else None
    nb = normalize(nbt.read(args.executed), target)
    nbt.write(nb, args.target)
    if target is not None and nbt.code_sources(target) != nbt.code_sources(nb):
        print(f"note: code cells differ from the previous {args.target}; review the diff before committing")
    print(f"normalized {args.executed} -> {args.target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
