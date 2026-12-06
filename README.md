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
│   └── notebooks/             NN_stage/NN_name.ipynb: 00_setup (environment check, input copy),
│                              01_inputs (census), 02_network (retweet network)
├── wlf/                       same shape as blm/; notebooks so far: environment check, input census
├── comparative/COMPARATIVE.md reserved for the cross-movement analysis
├── src/
│   ├── common/                env.py (Drive root, commit, legacy folder), artifacts.py (file registry),
│   │                          run_report.py (aggregate run reports), census.py (input counts),
│   │                          networks.py (retweet networks)
│   ├── blm/                   paths.py, the BLM file registry; BLM-specific code
│   └── wlf/                   paths.py, the WLF file registry; WLF-specific code
├── tools/                     notebooks.py (the template), create_notebook.py, check_notebooks.py,
│                              normalize_notebook.py, render_drive_tree.py, pull_runs.py
├── tests/                     unit tests: python -m unittest discover -s tests
├── bin/                       housekeeping-checks.sh
├── results/<pipeline>/        runs/ (run reports), figures/, exports/, MANIFEST.md
└── _local/                    gitignored: legacy code mirror and Drive listings, inbox/ for run reports,
                               governance/ (the private governance document)
```

## Coming back after time away

Read in this order; about fifteen minutes.

1. This README: the status table and **Next steps** below.
2. The pipeline document you will work on, [blm/BLM_PIPELINE.md](blm/BLM_PIPELINE.md) or [wlf/WLF_PIPELINE.md](wlf/WLF_PIPELINE.md): its **Status** block, then **Runs owed**.
3. The latest run reports in `results/<pipeline>/runs/` (newest filename last).
4. **Workflow** below, then [CLAUDE.md](CLAUDE.md): the rules, and which document answers which question.
5. Before running anything on Colab: [docs/COLAB_ROUNDTRIP.md](docs/COLAB_ROUNDTRIP.md). Before handling data: the open questions in [docs/DATA_GOVERNANCE.md](docs/DATA_GOVERNANCE.md).

To check the repo is sound at any point: `bash bin/housekeeping-checks.sh`.

## Status

As of 2026-12-06. The processing scaffold is the methodology below plus, for each pipeline, the stages that turn the selected data into a verified base for analysis.

| Pipeline | Data selected | Built and verified | Next step |
|:---|:---|:---|:---|
| BLM | Yes, 2026-12-05 ([blm/BLM_LEGACY.md](blm/BLM_LEGACY.md)) | `00/00` environment check, `00/01` input copy (14 files, 32.3 GB), `01/01` input census, `02/01` retweet network matched to the legacy communities. **Scaffold complete.** Stages 03 to 05 are defined, not built ([blm/BLM_PIPELINE.md](blm/BLM_PIPELINE.md)). | Analysis, starting with stage 03 when needed |
| WLF | Yes, 2026-12-05 ([wlf/WLF_LEGACY.md](wlf/WLF_LEGACY.md)) | `00/00` environment check. `01/01` input census written, not run. | Answer governance questions 6 and 13; then copy the inputs and run the census ([wlf/WLF_PIPELINE.md](wlf/WLF_PIPELINE.md)) |

## Next steps

1. **WLF data questions.** Answer governance questions 6 and 13 in the private governance document (see [docs/DATA_GOVERNANCE.md](docs/DATA_GOVERNANCE.md)). No WLF file goes to Drive before then.
2. **WLF inputs.** Then copy the 55 selected files into `Twitter Protests/WLF/inputs/` (its copy notebook is written only after step 1), and run the WLF census `01/01`.
3. **Analysis.** Build the remaining stages of each pipeline as the analysis needs them, from their specifications in the pipeline documents.

## Workflow

### Four places, one job each

| Place | Holds | Who works there |
|:---|:---|:---|
| **This repo** (GitHub, public) | Code, notebooks without outputs, the pipeline documents, the file registries, run reports | The agent writes; the owner approves every push |
| **Your machine** | The clone, and `_local/` (gitignored): the legacy code mirror, the report inbox, the private governance document | The agent and the owner |
| **Google Drive**, `My Drive/Colab Projects/Twitter Protests/` | All data: `BLM/` and `WLF/` with `inputs/`, `data/`, `runs/`; `governance/` | Notebooks write it; people only add inputs and the governance document |
| **Google Colab** | Computation; keeps nothing | The owner clicks Run all; the notebook does the rest |

Data never enters git, and code never lives only on Drive. They meet only on Colab, at a known commit.

### The loop

1. **Write** (agent). A notebook from the template (`tools/create_notebook.py`), shared code in `src/common/` with unit tests, a dry run of the notebook locally on synthetic files. `bash bin/housekeeping-checks.sh` must pass. Commit.
2. **Push** (owner approves). Colab can only run what is on GitHub.
3. **Run** (owner, on Colab). Open the notebook from GitHub (`https://colab.research.google.com/github/IgnacioOQ/Twitter_Protests/blob/main/<path>`), Run all with `SMOKE_TEST = True` (a quick trial on a slice, which writes no data), then with `SMOKE_TEST = False`. Large inputs need a high-RAM runtime.
4. **Return** (owner). Download the run reports from `<pipeline>/runs/` on Drive into `_local/inbox/`.
5. **Check** (agent). `python tools/pull_runs.py <pipeline>` validates them; then the commit is the pushed one, the run clean, smoke off, and the counts agree with each other and with the legacy figures.
6. **Record** (agent). Status, Answer sheet (every number cites its report), Decisions and Runs owed in the pipeline document; this table. Commit; the owner approves the push.

The full procedure, and what to do when a run fails, is in [docs/COLAB_ROUNDTRIP.md](docs/COLAB_ROUNDTRIP.md).

### What holds it together

- **The registry** (`src/<pipeline>/paths.py`) lists every Drive file and the notebook that writes it. Notebooks take every path from it; the Drive tree in each pipeline document is generated from it.
- **Run reports** are the only thing that comes back from Drive: counts, parameters and the commit, never text, ids or handles (checked when written and when pulled).
- **The pipeline documents** are each pipeline's state: status, answer sheet, stages, decisions, runs owed, copy list.
- **Housekeeping** checks the rules mechanically before every commit: nothing sensitive or Drive-linked in git, notebooks clean and from the template, the two pipelines independent, documents matching the registries.
- **Shared code** in `src/common/` computes both cases the same way.

### Who decides

- **The owner:** which data, the governance answers, every push, every Colab run, moving reports.
- **The agent:** code, tests, checking reports, keeping the documents current; tasks and session history in the planner, when one is used.
- **A collaborator** with write access follows the same loop and pushes under their own judgment ([CLAUDE.md](CLAUDE.md), rule 7).

## The manuscript

The manuscript lives outside git (Overleaf or Google Docs). `manuscript/`, `slides/` and every PDF are ignored on purpose; see [PUBLICATION_CHECKLIST.md](PUBLICATION_CHECKLIST.md).
