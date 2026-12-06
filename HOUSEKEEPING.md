---
status: active
type: workflow
description: Recurring sanity check for Twitter_Protests; runs bin/housekeeping-checks.sh and records a Latest Report.
last_checked: '2026-12-05'
---

# Housekeeping

A check that the repo's four commitments still hold: the two pipelines are **independent**, code and data stay **separate**, a person can **re-enter** the repo from its documents, and every number is **traceable** to a run. Run it before committing a batch of changes, after pulling run reports, and before any push.

Cut down for a research repo from a general housekeeping template: no format, lint or type gates (research code, not production), and no separate `housekeeping_log.jsonl` archive (the `*.jsonl` boundary rule ignores it; git history of this file is the archive).

## 1. Run the checks

```bash
bash bin/housekeeping-checks.sh
```

One command, one summary table, `OVERALL: PASS` or `FAIL`. Every check runs even when an earlier one fails, and every check passes on an empty set.

| Check | Commitment | What fails it |
|:---|:---|:---|
| `boundary` | Separation | A canary path (manuscript, PDF, `_local/`, each ignored data extension, agent config, `.env`) not ignored; `_local/` ignored only by a clone-local rule; a tracked data file; a tracked file over 5 MB |
| `notebooks` | Separation, traceability | Any tracked notebook failing `tools/check_notebooks.py`: outputs, a changed bootstrap cell, missing sections or run-report cells, Colab cell shape, literal Drive paths, an import of the other pipeline |
| `independence` | Independence | `src.wlf` mentioned under `blm/` or `src/blm/`, `src.blm` under `wlf/` or `src/wlf/`, either under `src/common/` |
| `registry_docs` | Re-entry | A pipeline document's Drive tree differing from its registry in `src/<pipeline>/paths.py` |
| `aggregates` | Separation | A run report in `results/*/runs/` failing the schema; any tracked file under `results/` holding 15 or more digits in a row (a run report's commit hash is checked exactly instead) |
| `drive_links` | Separation | A Google Drive, Docs or Colab-Drive link in any tracked file |
| `figures` | Traceability | A figure in `results/*/figures/` with no row in its `MANIFEST.md`, or a row naming a missing figure |
| `unit_tests` | All | `python -m unittest discover -s tests -t .` failing |

Each check was seen to fail on a deliberate violation in a scratch copy on 2026-12-05 (see the first report below).

## 2. What the script does not cover

These are the reviewer's steps:

1. **Compare with the previous Latest Report**: test count steady or rising; nothing that passed now fails.
2. **Documents are true.** Each pipeline document's Status, Answer sheet and Runs owed match the run reports in `results/<pipeline>/runs/`; the README status table matches the pipeline documents.
3. **Open questions** (the private governance document named in `docs/DATA_GOVERNANCE.md`) that have been answered are recorded there with date and source.
4. Whether notebooks still run on Colab: only a run shows that (see `docs/COLAB_ROUNDTRIP.md`).

## 3. Report

Replace the Latest Report below with this run's, in the same compact shape. Add Notable or Outstanding only when there is something to say. Earlier reports are in the git history of this file.

Anything found and not fixed goes where the next person will see it: the task store if you use one, otherwise the Runs owed of the pipeline document concerned or the README's next steps. It must not live only in this report.

## Latest Report

**Date:** 2026-12-05
**Trigger:** First run, on the finished scaffold (two pipeline shells, no dataset, two environment-check notebooks).

```yaml
boundary:       ok (25 canaries)
notebooks:      { passed: 2, failed: 0 }
independence:   ok
registry_docs:  ok (2 documents)
aggregates:     { run_reports: 0, problems: 0 }
drive_links:    ok
figures:        { figures: 0, problems: 0 }
tests:          { passed: 65, failed: 0, skipped: 0 }
```

### Notable

Every check was proven to fail on a deliberate violation, each in its own scratch copy of the repo: `*.pkl` removed from `.gitignore`; a tracked `.parquet`; an output added to a notebook; a `src.wlf` mention under `src/blm/`; an undeclared registry entry (which also fails `unit_tests`, by design); a 15-digit count in a run report; a 19-digit number in an export table; a Drive folder link in a document; a figure with no manifest row; a manifest row with no figure; a failing unit test. Each failed only the check it targeted.
