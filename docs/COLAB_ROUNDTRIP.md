# The Colab round trip

Code is edited here, runs on Google Colab, reads and writes data on Google Drive, and comes back as an **aggregate run report**. Tracked notebooks carry no outputs, so the run report is the evidence for every number in a pipeline document. This document is the procedure both collaborators follow; who does each step is in the README, **Workflow**. How a notebook is built is in [NOTEBOOK_SETUP.md](NOTEBOOK_SETUP.md).

## First-time setup

Once per person. About ten minutes.

1. **Repo access.** The repository `IgnacioOQ/Twitter_Protests` is public, so Colab clones it with no token or secret. To push, ask the owner for write access.
2. **Drive folder.**
   - The owner: in Google Drive, inside `My Drive/Colab Projects`, create a folder named `Twitter Protests`. Share it with named people only, never by link.
   - A collaborator: add a shortcut to the shared `Twitter Protests` folder inside your own `My Drive/Colab Projects`. If your path differs, add a Colab secret, `PROTESTS_DRIVE_ROOT`, holding the folder's full path as Colab sees it (it starts with the Drive mount point, then `My Drive/...`). The setup cell prints every location it tried if it cannot find the folder.
3. **Local setup.** In your clone: `sh setup.sh`. It creates `.venv`, installs the core requirements and installs the filter that strips notebook outputs on commit.
4. **First run.** Run the environment-check notebook of each pipeline (`blm/notebooks/00_setup/00_environment_check.ipynb`, and the same under `wlf/`), using the loop below. They read no data and prove that your Drive access and your paths work.

## The loop

1. **Edit in the repo**, never in Colab. Create notebooks with `tools/create_notebook.py`; check them with `tools/check_notebooks.py`.
2. **Commit and push.** Colab clones from GitHub, so it can only run what has been pushed.
3. **Open the notebook in Colab from GitHub.** It need not be on Drive. Open `https://colab.research.google.com/github/IgnacioOQ/Twitter_Protests/blob/main/<path to the notebook>` in the browser, or in Colab use File → Open notebook → GitHub, enter `IgnacioOQ/Twitter_Protests` and pick the notebook. Do not upload the notebook to Drive to run it: the copy drifts from the repo and Colab stamps it with a Drive file id.
4. **Run in smoke mode first** (`SMOKE_TEST = True`, the default): Runtime → Run all. Allow the Drive mount when asked. Smoke mode reads a slice and writes no data file (a copy notebook only checks its sources). Then set `SMOKE_TEST = False` and run in full. A freshly opened notebook starts at `True` again. Notebooks that read the large inputs need a high-RAM runtime (Runtime → Change runtime type); if the runtime crashes for memory, switch to it and run again. The environment-check notebooks read no data, so one run of them is enough.
5. **The run report lands on Drive**, in the pipeline's `runs/` folder: `Twitter Protests/BLM/runs/` or `Twitter Protests/WLF/runs/`. Its name is `<NN-NN>__<UTC time>.json`, where `NN-NN` is the notebook id.
6. **Optionally, keep the executed notebook on Drive**, in the same `runs/` folder (File → Save a copy in Drive, then move it). It stays on Drive and never comes into git. The run report, not the notebook, is the evidence.
7. **Download the report** from Drive into `_local/inbox/` in your clone.
8. **Pull it:** `python tools/pull_runs.py <pipeline>` (the source defaults to `_local/inbox/`). It validates the report, copies it into `results/<pipeline>/runs/`, and prints each count beside the previous run of the same notebook.
9. **Check it** (next section), then **update the pipeline document**: Status block, Answer sheet (citing the report's filename), Runs owed.
10. **Commit** the report and the document.

## What to check when a report comes back

- **The commit is a pushed commit**, and the one intended: `git branch -r --contains <commit>` lists `origin/main` (or the branch run).
- **`dirty` is false.** A dirty run does not correspond to any commit; rerun it.
- **`smoke_test`** is what was intended. A smoke-test number never enters the answer sheet as a result.
- **Counts are consistent** with the previous report of the same notebook (`pull_runs.py` prints the changes) and with the upstream notebooks' reports: rows written by one notebook are the rows read by the next.
- **The pipeline is right**, and `artifacts` lists what the notebook was meant to read and write.

## Rules

- **Never use "Save a copy in GitHub" from Colab.** It commits the executed notebook with its outputs, which can carry tweet text, handles and ids.
- **Executed notebooks live on Drive and in `_local/`, never in git.** If you want a notebook's code changes from Colab, redo them in the repo; `tools/normalize_notebook.py` builds the commit form of a downloaded notebook when that is easier.
- **A number enters a pipeline document only with the filename of the report it came from.**
- **Only aggregates leave Drive.** The run-report writer refuses a string over 80 characters and any run of 15 or more digits, the length of a tweet or user id.

## The return path

Reports come back by hand: download from Drive into `_local/inbox/`. Someone who has the project folder mounted locally through Google Drive for Desktop could later point `pull_runs.py` at the mounted `runs/` folder instead; nothing depends on it.
