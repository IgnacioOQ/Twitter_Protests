# Notebook setup

Every notebook in both pipelines is built from one template, defined in [tools/notebooks.py](../tools/notebooks.py). This document explains the pattern and the reason for each cell. How a notebook is run on Colab and its results brought back is in [COLAB_ROUNDTRIP.md](COLAB_ROUNDTRIP.md).

## The three commands

```bash
# Create: blm/notebooks/02_census/01_daily_counts.ipynb, notebook id 02/01
python tools/create_notebook.py blm 02_census 01_daily_counts

# Check every tracked notebook (or name some)
python tools/check_notebooks.py [paths]

# Normalize a notebook downloaded from Colab into its commit form
python tools/normalize_notebook.py <executed.ipynb> <target.ipynb>
```

## Where notebooks live, and their ids

`<pipeline>/notebooks/NN_stage/NN_name.ipynb`. The **notebook id** is `<stage number>/<notebook number>`, for example `02/01`. Run reports, the file registry (`written_by`) and the pipeline documents all name a notebook by this id.

## The pattern

Each section is a level-one heading, so it folds to one line in Colab. Every section except the title starts collapsed: the notebook opens on its title and abstract. Colab rewrites the fold state whenever it saves, so treat it as the initial state only.

### Title and abstract

Purpose in one paragraph, then the inputs and outputs **by registry key**. A reader learns what the notebook touches without opening a cell.

### Setup

| Cell | What it does | Why |
|:---|:---|:---|
| 1. Bootstrap | Sets `RUNNING_LOCALLY` and `REPO_REF`. On Colab: clones the public repo afresh (no token) and checks out `REPO_REF`. Then `os.chdir` to the repo and puts it on `sys.path`. | A notebook must have the repo before it can import `src`. The cell is **identical in every notebook**, and the checker compares it byte for byte, so a fix is made once in the template and never drifts. |
| 2. Environment | `ENV = setup("<pipeline>", RUNNING_LOCALLY)` | Mounts Drive on Colab, finds the project folder, records the commit and whether the clone is dirty, loads the pipeline's file registry. `ENV.root`, `ENV.commit`, `ENV.registry`. |
| 3. Installs | `PIP_PACKAGES`, installed on Colab only | Only what Colab lacks. |
| 4. Imports | Third-party imports, one per line | All imports in one place. |
| 5. Project imports | `src.common` and `src.<pipeline>` only, including `RunReport` | Never the other pipeline. |

Details that keep the guards honest:

- **`os.chdir` and `subprocess.run`, never `%cd`, `!git` or `!pip`.** Line magics run regardless of the surrounding `if`, so they cannot be guarded by `RUNNING_LOCALLY`.
- **`REPO_REF`** is `main` by default. Set it to a commit to rerun a notebook exactly as it was.
- **Locally**, set `RUNNING_LOCALLY = True` in your working copy only; the checker fails a committed notebook whose bootstrap differs from the template.

### Parameters

`SMOKE_TEST`, `SMOKE_TEST_N`, `SEED`, then the notebook's own knobs. Every tunable value is here, named, and nowhere else, and goes into `PARAMS` so the run report records it. Run in smoke mode first.

The next cell starts the run report: `REPORT = RunReport(ENV, "<notebook id>", PARAMS)`. The id must match the notebook's location; the checker enforces it.

### Load, Compute, Save

- **Load:** every input path comes from `ENV.registry.require("<key>")`, which fails naming the key and the full path if the file is missing. Assert on what was loaded, and record it: `REPORT.artifact("<key>", rows=len(df))`.
- **Compute:** heavy logic lives in `src/`, not in cells.
- **Save:** every output path comes from `ENV.registry.path("<key>")`. Declare a new key in `src/<pipeline>/paths.py` first, then regenerate the Drive tree in the pipeline document. Record each output with `REPORT.artifact(...)` and the key numbers with `REPORT.count(...)` and `REPORT.metric(...)`.

No notebook builds a Drive path from a string. The checker refuses a literal Drive mount path or `My Drive` anywhere in a notebook.

### Run report

The last working cell is `REPORT.write()`. It saves `<NN-NN>__<UTC time>.json` in the pipeline's `runs/` folder on Drive, holding the pipeline, notebook id, commit, dirty flag, start and end time, smoke flag, seed, parameters, the artifacts read and written with row counts, and the counts and metrics. Aggregates only: it refuses any string over 80 characters and any run of 15 or more digits (the length of a tweet or user id), naming the offending key. The module is [src/common/run_report.py](../src/common/run_report.py).

### Teardown

Disconnects the Colab runtime, guarded by `AUTO_DISCONNECT = False`. Leave it off while iterating: an ungated disconnect destroys the evidence of a failed run. Turn it on only for an unattended run whose results are already saved.

## Colab flavour

Notebooks are stored as Colab writes them: `nbformat` 4, `nbformat_minor` 0, each cell's id in `metadata.id`, no top-level id, and a `metadata` dict on every cell. Colab's loader fails to open a notebook with a cell that has no `metadata`. The serialization (indent 1, sorted keys) is the same as the nbstripout filter's, so a clean notebook does not change when staged.

## What the checker refuses

Outputs or execution counts; a bootstrap cell that differs from the template; a second cell that is not the setup call, or calls it for the wrong pipeline; a missing or out-of-order section; a run report not started with the notebook's own id, or never written; a broken Colab cell shape; a literal Drive path; an import of the other pipeline. It passes when there are no notebooks.

## Normalizing a Colab download

A notebook downloaded from Colab after a run carries outputs, execution counts, Colab's own serialization, and cell metadata including `executionInfo`, which names the Colab user. `normalize_notebook.py` clears outputs and counts, keeps only `id`, the JupyterLab fold flag and `tags` in cell metadata, restores the notebook-level metadata from the target (or the template), writes the repo serialization, and refuses to write if any code-cell source changed. Keep the executed copy on Drive or in `_local/`, never in git.
