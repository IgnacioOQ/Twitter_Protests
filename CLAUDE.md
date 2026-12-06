# CLAUDE.md

**This file is self-contained.** It needs no MCP server, knowledge base or task store. A collaborator's agent, or a person, can follow it with only this repository, Google Colab and Google Drive.

## What this repo is

The code for one comparative paper on online protest: Black Lives Matter (BLM) and Women, Life, Freedom (WLF). Two independent pipelines, `blm/` and `wlf/`, share method code through `src/common/`. Code is in git, data is on Google Drive, computation runs on Google Colab. Start with [README.md](README.md).

## Hard rules

1. **Nothing sensitive in git.** No tweet text, tweet or user id, handle, name, anonymization key or dictionary, and no third-party dataset, in whole or in part. Data files are ignored by extension; JSON and CSV are not, so check them yourself.
2. **No notebook outputs in git.** Tracked notebooks are stored clean. Results come back as aggregate run reports.
3. **Never use "Save a copy in GitHub" from Colab.** It commits the executed notebook, outputs included.
4. **`blm` and `wlf` never import or read each other.** Not their code, not their Drive folders, not their results. `src/common/` imports neither. Only `comparative/` reads both, and only `results/*/exports/`.
5. **Notebooks take Drive paths from the registry only** (`src/<pipeline>/paths.py`). No path is built from a string in a notebook, and no literal `/content/drive` or `My Drive` appears in one.
6. **No stage may depend on raw or full data.** The project uses only some of the already-processed data.
7. **No push without the owner's approval.** This binds agents: commit locally and ask before every `git push`, including the push a Colab run needs (see [docs/COLAB_ROUNDTRIP.md](docs/COLAB_ROUNDTRIP.md)). People with write access push under their own judgment.
8. **Never write to the legacy Drive folders.** They are archives. The new project folder is `My Drive/Colab Projects/Twitter Protests/`.
9. **No Drive links or folder ids in tracked files.** Name a Drive folder by its path.

## Document map

| Question | File |
|:---|:---|
| What is the project, and where is everything? | [README.md](README.md) |
| How do the repo, the machine, Drive and Colab work together, and who does what? | [README.md](README.md), Workflow |
| What state is a pipeline in, what are its numbers, what is owed? | [blm/BLM_PIPELINE.md](blm/BLM_PIPELINE.md), [wlf/WLF_PIPELINE.md](wlf/WLF_PIPELINE.md) |
| Which data, under what terms, and what may leave Drive? | [docs/DATA_GOVERNANCE.md](docs/DATA_GOVERNANCE.md) |
| What is kept out of git, and why? | [PUBLICATION_CHECKLIST.md](PUBLICATION_CHECKLIST.md) |
| How is a notebook built? | [docs/NOTEBOOK_SETUP.md](docs/NOTEBOOK_SETUP.md) |
| How does a run get from Colab back into the repo? | [docs/COLAB_ROUNDTRIP.md](docs/COLAB_ROUNDTRIP.md) |
| How do I check the repo is still sound? | [HOUSEKEEPING.md](HOUSEKEEPING.md) |
| Which Drive file does which notebook write? | `src/<pipeline>/paths.py`, rendered in each pipeline document's Drive tree |
| Which figure came from which run? | `results/<pipeline>/MANIFEST.md` |
| What is the cross-movement analysis allowed to read? | [comparative/COMPARATIVE.md](comparative/COMPARATIVE.md) |

## What to update when

- **A run report comes back:** pull it with `python tools/pull_runs.py <pipeline>` (from `_local/inbox/`), check it as in [docs/COLAB_ROUNDTRIP.md](docs/COLAB_ROUNDTRIP.md), then update the pipeline document's Status block and Answer sheet, citing the report's filename, and remove the run from Runs owed.
- **A notebook reads or writes a new Drive file:** declare it in `src/<pipeline>/paths.py`, then regenerate the pipeline document's Drive tree with `tools/render_drive_tree.py`.
- **A figure is added to `results/<pipeline>/figures/`:** a row in that pipeline's `MANIFEST.md`.
- **A decision is made about a pipeline:** a dated row in its Decisions table.
- **The state of a pipeline changes:** the README's status table and Next steps.

## Notebooks

Details in [docs/NOTEBOOK_SETUP.md](docs/NOTEBOOK_SETUP.md). The template lives in `tools/notebooks.py`; change it there, never in one notebook.

- **Create:** `python tools/create_notebook.py <pipeline> <stage folder> <name>`
- **Check:** `python tools/check_notebooks.py [paths]`
- **Normalize** a notebook downloaded from Colab before committing: `python tools/normalize_notebook.py <executed.ipynb> <target.ipynb>`

## Before committing

Run `bash bin/housekeeping-checks.sh` (all checks must pass; see [HOUSEKEEPING.md](HOUSEKEEPING.md)). Unit tests alone: `python -m unittest discover -s tests`. A new clone runs `sh setup.sh` first, which installs the filter that strips notebook outputs.
