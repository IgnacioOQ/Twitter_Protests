"""Environment setup for a notebook: Drive root, commit, and file registry.

Called once per notebook, in the second setup cell::

    ENV = setup("blm", RUNNING_LOCALLY)

On Colab it mounts Drive. It then finds the project folder, which
collaborators may reach through different paths, by trying an ordered list
of candidates. ``PROTESTS_DRIVE_ROOT`` (an environment variable, or on Colab
a secret of that name) overrides the search. The project folder's name lives
in :data:`PROJECT_FOLDER` and nowhere else.
"""

from __future__ import annotations

import importlib
import os
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Mapping

from src.common.artifacts import Registry

# The project folder, relative to "My Drive". Change it here only.
PROJECT_FOLDER = Path("Colab Projects") / "Twitter Protests"
PIPELINE_FOLDERS = {"blm": "BLM", "wlf": "WLF"}
OVERRIDE_VAR = "PROTESTS_DRIVE_ROOT"
COLAB_MOUNT = Path("/content/drive")
REPO_ROOT = Path(__file__).resolve().parents[2]


class DriveRootNotFound(FileNotFoundError):
    """The project folder could not be found in any candidate location."""


@dataclass(frozen=True)
class Env:
    """What a notebook needs to know about where and at what commit it runs."""

    pipeline: str
    root: Path
    commit: str
    dirty: bool
    registry: Registry


def pipeline_folder(pipeline: str) -> str:
    try:
        return PIPELINE_FOLDERS[pipeline]
    except KeyError:
        raise ValueError(f"unknown pipeline {pipeline!r}; expected one of {sorted(PIPELINE_FOLDERS)}") from None


def candidate_roots(running_locally: bool, home: Path | None = None, volumes: Path = Path("/Volumes")) -> list[Path]:
    """Where the project folder may be, in the order they are tried."""
    if not running_locally:
        return [COLAB_MOUNT / "My Drive" / PROJECT_FOLDER, COLAB_MOUNT / "MyDrive" / PROJECT_FOLDER]
    home = Path.home() if home is None else home
    candidates = []
    # Google Drive for Desktop on macOS: one folder per signed-in account.
    cloud = home / "Library" / "CloudStorage"
    if cloud.is_dir():
        for account in sorted(cloud.glob("GoogleDrive-*")):
            candidates.append(account / "My Drive" / PROJECT_FOLDER)
    # Older Drive for Desktop mount points.
    candidates.append(volumes / "GoogleDrive" / "My Drive" / PROJECT_FOLDER)
    candidates.append(home / "Google Drive" / "My Drive" / PROJECT_FOLDER)
    return candidates


def read_override(running_locally: bool, environ: Mapping[str, str] | None = None,
                  secret_reader: Callable[[str], str | None] | None = None) -> str | None:
    """The override from the environment, or on Colab from the secret of the same name."""
    environ = os.environ if environ is None else environ
    value = environ.get(OVERRIDE_VAR)
    if value:
        return value
    if running_locally:
        return None
    reader = _colab_secret if secret_reader is None else secret_reader
    return reader(OVERRIDE_VAR) or None


def _colab_secret(name: str) -> str | None:
    try:
        from google.colab import userdata  # type: ignore[import-not-found]
        return userdata.get(name)
    except Exception:  # missing secret, notebook access off, or not on Colab
        return None


def resolve_project_root(candidates: list[Path], override: str | None = None) -> Path:
    """The project folder: the override if given, else the first candidate that exists."""
    if override:
        path = Path(override).expanduser()
        if path.is_dir():
            return path
        raise DriveRootNotFound(
            f"{OVERRIDE_VAR} is set to {override!r}, which is not a folder. "
            f"Fix or remove it; see docs/COLAB_ROUNDTRIP.md."
        )
    for path in candidates:
        if path.is_dir():
            return path
    tried = "\n".join(f"  - {p}" for p in candidates) or "  (none)"
    raise DriveRootNotFound(
        f"Project folder '{PROJECT_FOLDER.as_posix()}' not found. Tried:\n{tried}\n"
        f"If you reach the folder by another path (for example through a shortcut), set "
        f"{OVERRIDE_VAR} to its full path: as an environment variable locally, or as a Colab "
        f"secret of that name with notebook access on. See docs/COLAB_ROUNDTRIP.md."
    )


class LegacyFolderNotFound(FileNotFoundError):
    """A legacy folder was not found, or was found more than once, under My Drive."""


def drive_bases(running_locally: bool) -> list[Path]:
    """The "My Drive" folders the project folder is looked for in, in the same order."""
    return [candidate.parents[len(PROJECT_FOLDER.parts) - 1] for candidate in candidate_roots(running_locally)]


def find_legacy_folder(name: str, bases: list[Path], max_depth: int = 4) -> Path:
    """The one folder called *name* within *max_depth* levels of the first base that exists.

    Legacy folders sit wherever their owner keeps them, so their location is
    searched for by name rather than written into tracked files. Read them only:
    nothing in this project writes to a legacy folder.
    """
    base = next((b for b in bases if b.is_dir()), None)
    if base is None:
        tried = "\n".join(f"  - {b}" for b in bases) or "  (none)"
        raise LegacyFolderNotFound(f"No My Drive folder found. Tried:\n{tried}")
    found = [p for depth in range(max_depth) for p in base.glob("*/" * depth + name) if p.is_dir()]
    if len(found) == 1:
        return found[0]
    if not found:
        raise LegacyFolderNotFound(
            f"Legacy folder {name!r} not found within {max_depth} levels of {base}. If it is only "
            f"under 'Shared with me', add a shortcut to it in My Drive and run again."
        )
    listing = "\n".join(f"  - {p}" for p in found)
    raise LegacyFolderNotFound(f"Legacy folder {name!r} found more than once:\n{listing}\nKeep one, or rename the others.")


def git_state(repo_root: Path = REPO_ROOT) -> tuple[str, bool]:
    """The commit checked out and whether tracked files differ from it."""
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo_root, capture_output=True,
                                text=True, check=True).stdout.strip()
        status = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=repo_root,
                                capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return "unknown", True
    return commit, bool(status.strip())


def load_registry(pipeline: str, root: Path | None = None) -> Registry:
    """The pipeline's registry, from ``src/<pipeline>/paths.py``."""
    pipeline_folder(pipeline)
    module = importlib.import_module(f"src.{pipeline}.paths")
    return Registry(module.ARTIFACTS, root=root)


def mount_drive() -> None:
    from google.colab import drive  # type: ignore[import-not-found]
    drive.mount(str(COLAB_MOUNT))


def setup(pipeline: str, running_locally: bool, *, candidates: list[Path] | None = None,
          override: str | None = None, repo_root: Path = REPO_ROOT) -> Env:
    """Mount Drive if on Colab, find the pipeline root, record the commit, load the registry.

    ``candidates`` and ``override`` are for tests; notebooks pass neither.
    """
    folder = pipeline_folder(pipeline)
    if not running_locally and candidates is None:
        mount_drive()
    if candidates is None:
        candidates = candidate_roots(running_locally)
    if override is None:
        override = read_override(running_locally)
    project_root = resolve_project_root(candidates, override)
    root = project_root / folder
    commit, dirty = git_state(repo_root)
    env = Env(pipeline=pipeline, root=root, commit=commit, dirty=dirty, registry=load_registry(pipeline, root))
    print(f"pipeline {pipeline} | root {root} | commit {commit[:12]}{' (dirty)' if dirty else ''}")
    return env
