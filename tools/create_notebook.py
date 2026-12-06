"""Create a notebook from the template.

    python tools/create_notebook.py <pipeline> <stage folder> <name>
    python tools/create_notebook.py blm 02_census 01_daily_counts
        -> blm/notebooks/02_census/01_daily_counts.ipynb, notebook id 02/01

Refuses to overwrite an existing notebook.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools import notebooks  # noqa: E402


def create(pipeline: str, stage_folder: str, name: str, repo_root: Path = REPO_ROOT) -> Path:
    name = name.removesuffix(".ipynb")
    path = repo_root / pipeline / "notebooks" / stage_folder / f"{name}.ipynb"
    if path.exists():
        raise FileExistsError(f"{path} already exists")
    notebooks.write(notebooks.build_notebook(pipeline, stage_folder, name), path)
    return path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pipeline", choices=notebooks.PIPELINES)
    parser.add_argument("stage_folder", help="for example 02_census")
    parser.add_argument("name", help="for example 01_daily_counts")
    args = parser.parse_args(argv)
    try:
        path = create(args.pipeline, args.stage_folder, args.name)
    except (FileExistsError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(f"created {path.relative_to(REPO_ROOT)} (notebook id {notebooks.notebook_id(args.stage_folder, args.name.removesuffix('.ipynb'))})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
