"""Copy a pipeline's selected inputs from its legacy Drive folder into ``inputs/``.

Shared by the copy notebooks of both pipelines (``00/01``). The registry says
what to copy: every ``input`` written by :data:`~src.common.artifacts.LEGACY_COPY`,
with its ``source`` (``<legacy folder>/<path inside it>``) and its destination
path. The legacy folder is only read. A file goes to a ``.partial`` name first,
so an interrupted copy never leaves a truncated file under the real name, and a
re-run skips files already copied with the same size.
"""

from __future__ import annotations

import shutil
from dataclasses import dataclass, field
from pathlib import Path

from src.common.artifacts import LEGACY_COPY, Artifact, Registry


@dataclass
class CopyPlan:
    legacy: Path
    to_copy: list[tuple[Artifact, Path, Path]] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)
    present: list[str] = field(default_factory=list)

    @property
    def declared(self) -> int:
        return len(self.to_copy) + len(self.missing) + len(self.present)

    @property
    def bytes_to_copy(self) -> int:
        return sum(source.stat().st_size for _, source, _ in self.to_copy)


def legacy_copies(registry: Registry) -> list[Artifact]:
    return [a for a in registry if a.kind == "input" and a.written_by == LEGACY_COPY]


def legacy_folder_name(registry: Registry) -> str:
    """The one legacy folder the registry's copies come from."""
    names = {a.source.split("/", 1)[0] for a in legacy_copies(registry)}
    if len(names) != 1:
        raise ValueError(f"inputs come from {len(names)} legacy folders, expected one: {sorted(names)}")
    return names.pop()


def plan_copy(registry: Registry, legacy: Path) -> CopyPlan:
    """Which inputs are missing at the source, already present, or still to copy."""
    plan = CopyPlan(legacy=legacy)
    for artifact in legacy_copies(registry):
        source = legacy / artifact.source.split("/", 1)[1]
        target = registry.path(artifact.key)
        if not source.is_file():
            plan.missing.append(artifact.key)
        elif target.is_file() and target.stat().st_size == source.stat().st_size:
            plan.present.append(artifact.key)
        else:
            plan.to_copy.append((artifact, source, target))
    return plan


def copy_planned(plan: CopyPlan, log=print) -> tuple[int, int]:
    """Copy every planned file; return the number of files and bytes copied."""
    copied = copied_bytes = 0
    for artifact, source, target in plan.to_copy:
        target.parent.mkdir(parents=True, exist_ok=True)
        partial = target.with_name(target.name + ".partial")
        shutil.copyfile(source, partial)
        partial.replace(target)
        copied += 1
        copied_bytes += target.stat().st_size
        log(f"copied   {artifact.key:40} {artifact.path}")
    return copied, copied_bytes
