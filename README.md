# Twitter Protests

> **Research question: to be written by the authors.**

This repository holds the code for a comparative study of online protest around Black Lives Matter and Women, Life, Freedom.

## The two cases

| | BLM | WLF |
|:---|:---|:---|
| Movement | Black Lives Matter | Women, Life, Freedom (Iran, 2022) |
| Period | | August to December 2022 (a before window and an after window) |
| Language | | Persian |
| Data source | Twitter API v1.1 streaming | The Mahsa Amini Corpus (MAC), University of Southern California |

Empty cells are not yet established. Sources and terms: [docs/DATA_GOVERNANCE.md](docs/DATA_GOVERNANCE.md).

The two pipelines are independent: they share no data and never import each other. They share method code only through `src/common/`, so both cases are computed the same way.

## Repo map

```text
Twitter_Protests/
├── README.md                  this file
├── CLAUDE.md                  rules for anyone (human or agent) changing the repo; self-contained
├── PUBLICATION_CHECKLIST.md   what is kept out of git, and why
├── HOUSEKEEPING.md            audit workflow; runs bin/housekeeping-checks.sh
├── .gitignore, .gitattributes the publication boundary and the notebook output filter
├── setup.sh                   local setup: .venv, requirements, notebook output filter
├── requirements.txt           core dependencies (requirements-deep.txt adds torch, transformers)
├── docs/
│   ├── DATA_GOVERNANCE.md     datasets, agreements, Drive access, open questions
│   ├── NOTEBOOK_SETUP.md      the notebook pattern both pipelines use
│   └── COLAB_ROUNDTRIP.md     edit here, run on Colab, bring the run report back
├── blm/
│   ├── BLM_PIPELINE.md        status, answer sheet, stages, decisions, runs owed, Drive tree
│   └── notebooks/             NN_stage/NN_name.ipynb; 00_setup/00_environment_check.ipynb so far
├── wlf/                       same shape as blm/
├── comparative/COMPARATIVE.md reserved for the cross-movement analysis
├── src/
│   ├── common/                env.py (Drive root, commit), artifacts.py (file registry),
│   │                          run_report.py (aggregate run reports); shared methods as they are ported
│   ├── blm/                   paths.py, the BLM file registry; BLM-specific code
│   └── wlf/                   paths.py, the WLF file registry; WLF-specific code
├── tools/                     notebooks.py (the template), create_notebook.py, check_notebooks.py,
│                              normalize_notebook.py, render_drive_tree.py, pull_runs.py
├── tests/                     unit tests: python -m unittest discover -s tests
├── bin/                       housekeeping-checks.sh
├── results/<pipeline>/        runs/ (run reports), figures/, exports/, MANIFEST.md
└── _local/                    gitignored: legacy code mirror, executed notebooks, inbox/
```

## Coming back after time away

Read in this order; about fifteen minutes.

1. This README: the status table and **Next steps** below.
2. The pipeline document you will work on, [blm/BLM_PIPELINE.md](blm/BLM_PIPELINE.md) or [wlf/WLF_PIPELINE.md](wlf/WLF_PIPELINE.md): its **Status** block, then **Runs owed**.
3. The latest run reports in `results/<pipeline>/runs/` (newest filename last). None exist yet.
4. [CLAUDE.md](CLAUDE.md): the rules, and which document answers which question.
5. Before running anything on Colab: [docs/COLAB_ROUNDTRIP.md](docs/COLAB_ROUNDTRIP.md). Before handling data: the open questions in [docs/DATA_GOVERNANCE.md](docs/DATA_GOVERNANCE.md).

To check the repo is sound at any point: `bash bin/housekeeping-checks.sh`.

## Status

As of 2026-12-05.

| Pipeline | Data selected | Stages defined | Last run | Next step |
|:---|:---|:---|:---|:---|
| BLM | Yes, 2026-12-05 ([blm/BLM_LEGACY.md](blm/BLM_LEGACY.md)) | None (only the `00/00` environment check) | None; the environment check is owed | Fill the pipeline document from the selection ([blm/BLM_PIPELINE.md](blm/BLM_PIPELINE.md)) |
| WLF | Yes, 2026-12-05 ([wlf/WLF_LEGACY.md](wlf/WLF_LEGACY.md)) | None (only the `00/00` environment check) | None; the environment check is owed | Fill the pipeline document; nothing to Drive before the data questions are answered ([wlf/WLF_PIPELINE.md](wlf/WLF_PIPELINE.md)) |

## Next steps

1. **Run the Colab smoke test** (owed): first-time setup and the two environment-check notebooks, as in [docs/COLAB_ROUNDTRIP.md](docs/COLAB_ROUNDTRIP.md). It needs no data and proves the whole loop.
2. **For each pipeline**, in order:
   1. Choose which already-processed files the project uses (only those; no raw or full data).
   2. Write the legacy inventory, `<pipeline>/<PIPELINE>_LEGACY.md`, from the local legacy mirror in `_local/legacy/` (gitignored; how to get it is in [docs/DATA_GOVERNANCE.md](docs/DATA_GOVERNANCE.md)). Choosing the files in step 1 is its first step.
   3. Fill the pipeline document: where it starts, stages, the registry inputs in `src/<pipeline>/paths.py`, and the rows of the dataset table in [docs/DATA_GOVERNANCE.md](docs/DATA_GOVERNANCE.md).
   4. Copy the selected files into the new Drive folder, then create and run the **input census**: notebook `01/01` of the pipeline (`01_inputs/01_input_census.ipynb`), which loads each selected input from the registry and records its row and column counts in a run report. It is the pipeline's first real stage.
3. **For WLF, before any file is copied to Drive:** answer the open questions in [docs/DATA_GOVERNANCE.md](docs/DATA_GOVERNANCE.md), in particular which forms of the MAC data may be stored on Drive. The draft data agreement keeps identifiable data on an offline machine.

## How code, Drive and Colab fit together

Code lives here, in git. Data lives on Google Drive, in `My Drive/Colab Projects/Twitter Protests/` with one folder per movement (`BLM/`, `WLF/`). Computation runs on Google Colab: a notebook opened from GitHub clones this repo at a given commit, mounts Drive, takes every file path from its pipeline's registry, and ends by writing an aggregate run report to the pipeline's `runs/` folder on Drive. That report, not the executed notebook, comes back into `results/<pipeline>/runs/` and is the evidence for every number in the pipeline documents. Tracked notebooks carry no outputs. The full loop is in [docs/COLAB_ROUNDTRIP.md](docs/COLAB_ROUNDTRIP.md).

## The manuscript

The manuscript lives outside git (Overleaf or Google Docs). `manuscript/`, `slides/` and every PDF are ignored on purpose; see [PUBLICATION_CHECKLIST.md](PUBLICATION_CHECKLIST.md).
