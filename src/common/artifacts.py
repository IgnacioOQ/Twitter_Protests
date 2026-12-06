"""The file registry: every Drive file a pipeline reads or writes, declared once.

Each pipeline declares its files in ``src/<pipeline>/paths.py`` as a tuple of
:class:`Artifact`. Notebooks ask the :class:`Registry` for paths and never
build them from strings. The Drive tree in each pipeline document is rendered
from the same declaration (``tools/render_drive_tree.py``), so the document
cannot drift from the code.

A path ending in ``/`` declares a folder rather than a file.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Iterable, Iterator

KINDS = ("input", "derived", "model", "figure", "report")

# Who writes an artifact: a notebook id "<stage>/<index>" such as "02/01",
# "legacy copy" for inputs copied from the legacy folders, or "every notebook"
# for shared folders such as runs/.
LEGACY_COPY = "legacy copy"
EVERY_NOTEBOOK = "every notebook"
_NOTEBOOK_ID = re.compile(r"^\d{2}/\d{2}$")
_KEY = re.compile(r"^[a-z][a-z0-9_]*$")


class RegistryError(ValueError):
    """A registry declaration is invalid."""


class ArtifactMissing(FileNotFoundError):
    """A required artifact is not on Drive."""


@dataclass(frozen=True)
class Artifact:
    key: str
    path: str
    kind: str
    written_by: str
    description: str
    source: str | None = None

    def __post_init__(self) -> None:
        if not _KEY.match(self.key):
            raise RegistryError(f"artifact key {self.key!r} must be lower_snake_case")
        if self.kind not in KINDS:
            raise RegistryError(f"artifact {self.key!r}: kind {self.kind!r} is not one of {KINDS}")
        if not (_NOTEBOOK_ID.match(self.written_by) or self.written_by in (LEGACY_COPY, EVERY_NOTEBOOK)):
            raise RegistryError(
                f"artifact {self.key!r}: written_by {self.written_by!r} must be a notebook id "
                f"like '02/01', {LEGACY_COPY!r} or {EVERY_NOTEBOOK!r}"
            )
        if self.written_by == LEGACY_COPY and not self.source:
            raise RegistryError(f"artifact {self.key!r}: a legacy copy must name its legacy source path")
        _check_relative(self.key, self.path)

    @property
    def is_folder(self) -> bool:
        return self.path.endswith("/")

    @property
    def parts(self) -> tuple[str, ...]:
        return PurePosixPath(self.path).parts


def _check_relative(key: str, path: str) -> None:
    pure = PurePosixPath(path)
    if not path or path in ("/", ".") or pure.is_absolute() or "\\" in path:
        raise RegistryError(f"artifact {key!r}: path {path!r} must be relative to the pipeline root")
    if any(part in ("..", ".") for part in path.rstrip("/").split("/")):
        raise RegistryError(f"artifact {key!r}: path {path!r} escapes the pipeline root")


class Registry:
    """The declared files of one pipeline, rooted at its Drive folder.

    ``root`` may be ``None`` when only the declaration is needed (rendering
    the Drive tree); :meth:`path` and :meth:`require` then refuse.
    """

    def __init__(self, artifacts: Iterable[Artifact], root: Path | None = None) -> None:
        self._artifacts: dict[str, Artifact] = {}
        seen_paths: dict[str, str] = {}
        for artifact in artifacts:
            if artifact.key in self._artifacts:
                raise RegistryError(f"duplicate artifact key {artifact.key!r}")
            normal = PurePosixPath(artifact.path).as_posix()
            if normal in seen_paths:
                raise RegistryError(
                    f"artifacts {seen_paths[normal]!r} and {artifact.key!r} declare the same path {artifact.path!r}"
                )
            self._artifacts[artifact.key] = artifact
            seen_paths[normal] = artifact.key
        self.root = Path(root) if root is not None else None

    def __iter__(self) -> Iterator[Artifact]:
        return iter(self._artifacts.values())

    def __len__(self) -> int:
        return len(self._artifacts)

    def __contains__(self, key: object) -> bool:
        return key in self._artifacts

    def artifact(self, key: str) -> Artifact:
        try:
            return self._artifacts[key]
        except KeyError:
            raise KeyError(f"no artifact {key!r} in the registry; declared keys: {sorted(self._artifacts)}") from None

    def path(self, key: str) -> Path:
        """The full path of an artifact under the pipeline root."""
        artifact = self.artifact(key)
        if self.root is None:
            raise RegistryError("this registry has no root; build it through src.common.env.setup()")
        return self.root.joinpath(*artifact.parts)

    def require(self, key: str) -> Path:
        """The full path of an artifact, which must already exist."""
        full = self.path(key)
        if not full.exists():
            raise ArtifactMissing(f"artifact {key!r} is missing: expected at {full}")
        return full

    def keys_of_kind(self, kind: str) -> list[str]:
        if kind not in KINDS:
            raise RegistryError(f"kind {kind!r} is not one of {KINDS}")
        return [a.key for a in self if a.kind == kind]
