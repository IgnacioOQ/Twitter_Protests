"""The two pipelines never import each other, and src/common imports neither.

A static scan of import statements, so it holds without running anything.
"""

import ast
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Package directory -> the packages it must never import.
FORBIDDEN = {
    "src/blm": ("src.wlf",),
    "src/wlf": ("src.blm",),
    "src/common": ("src.blm", "src.wlf"),
}


def imported_modules(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(), filename=str(path))
    names = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.append(node.module)
            names.extend(f"{node.module}.{alias.name}" for alias in node.names)
    return names


def violations(root: Path = ROOT) -> list[str]:
    found = []
    for package, forbidden in FORBIDDEN.items():
        for path in sorted((root / package).rglob("*.py")):
            for name in imported_modules(path):
                if any(name == f or name.startswith(f + ".") for f in forbidden):
                    found.append(f"{path.relative_to(root)} imports {name}")
    return found


class IndependenceTest(unittest.TestCase):
    def test_no_cross_pipeline_imports(self):
        self.assertEqual(violations(), [])

    def test_scan_catches_a_violation(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for package in FORBIDDEN:
                (root / package).mkdir(parents=True)
            (root / "src/blm/bad.py").write_text("from src.wlf.paths import ARTIFACTS\n")
            (root / "src/common/bad.py").write_text("import src.blm.paths\n")
            (root / "src/wlf/bad.py").write_text("from src import blm\n")
            offenders = {v.split(" imports ")[0] for v in violations(root)}
            self.assertEqual(offenders, {"src/blm/bad.py", "src/common/bad.py", "src/wlf/bad.py"})


if __name__ == "__main__":
    unittest.main()
