"""Render a pipeline's registry as a Drive tree tagged with who writes each file.

    python tools/render_drive_tree.py blm                          # print the tree
    python tools/render_drive_tree.py blm --check blm/BLM_PIPELINE.md   # exit 1 if the document differs
    python tools/render_drive_tree.py blm --write blm/BLM_PIPELINE.md   # replace the block in the document

The block in the document sits between ``<!-- drive-tree:begin ...-->`` and
``<!-- drive-tree:end -->`` inside a ``text`` code fence.
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.common.artifacts import Registry  # noqa: E402
from src.common.env import load_registry, pipeline_folder  # noqa: E402

BLOCK = re.compile(
    r"(?P<head><!-- drive-tree:begin[^>]*-->\n```text\n)(?P<body>.*?)(?P<tail>```\n<!-- drive-tree:end -->)",
    re.DOTALL,
)


def render(registry: Registry, root_name: str) -> str:
    """The tree as text, one line per folder or file, ending with a newline."""
    tree: dict = {}
    for artifact in registry:
        node = tree
        parts = artifact.parts
        for i, part in enumerate(parts):
            last = i == len(parts) - 1
            name = part + ("/" if (not last or artifact.is_folder) else "")
            entry = node.setdefault(name, {"children": {}, "tag": None})
            if last:
                entry["tag"] = artifact.written_by
            node = entry["children"]

    rows: list[tuple[str, str | None]] = [(f"{root_name}/", None)]

    def walk(children: dict, prefix: str) -> None:
        names = list(children)
        for i, name in enumerate(names):
            last = i == len(names) - 1
            rows.append((f"{prefix}{'└── ' if last else '├── '}{name}", children[name]["tag"]))
            walk(children[name]["children"], prefix + ("    " if last else "│   "))

    walk(tree, "")
    width = max(len(text) for text, _ in rows)
    lines = [f"{text.ljust(width)}  [{tag}]" if tag else text for text, tag in rows]
    return "\n".join(line.rstrip() for line in lines) + "\n"


def render_pipeline(pipeline: str) -> str:
    return render(load_registry(pipeline), pipeline_folder(pipeline))


def document_block(text: str) -> str:
    match = BLOCK.search(text)
    if not match:
        raise ValueError("no drive-tree block (<!-- drive-tree:begin --> ... <!-- drive-tree:end -->) in the document")
    return match.group("body")


def replace_block(text: str, tree: str) -> str:
    document_block(text)
    return BLOCK.sub(lambda m: m.group("head") + tree + m.group("tail"), text, count=1)


def check(document: Path, tree: str) -> list[str]:
    """Differences between the document's block and the rendered tree; empty when they agree."""
    current = document_block(document.read_text())
    return list(difflib.unified_diff(current.splitlines(), tree.splitlines(), "document", "registry", lineterm=""))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pipeline", choices=["blm", "wlf"])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", type=Path, metavar="DOCUMENT")
    group.add_argument("--write", type=Path, metavar="DOCUMENT")
    args = parser.parse_args(argv)

    tree = render_pipeline(args.pipeline)
    if args.check:
        diff = check(args.check, tree)
        if diff:
            print(f"{args.check}: Drive tree differs from src/{args.pipeline}/paths.py", file=sys.stderr)
            print("\n".join(diff), file=sys.stderr)
            print(f"Fix: python tools/render_drive_tree.py {args.pipeline} --write {args.check}", file=sys.stderr)
            return 1
        print(f"{args.check}: Drive tree matches the registry")
        return 0
    if args.write:
        args.write.write_text(replace_block(args.write.read_text(), tree))
        print(f"{args.write}: Drive tree written")
        return 0
    sys.stdout.write(tree)
    return 0


if __name__ == "__main__":
    sys.exit(main())
