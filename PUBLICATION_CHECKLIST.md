# Publication checklist

This repository is **public** (decision of 2026-12-06). It was published as a single fresh commit, so the private history, which held the data-agreement summary and the legacy key scan, was never published; that material lives in the private governance document named in [docs/DATA_GOVERNANCE.md](docs/DATA_GOVERNANCE.md). Everything below is excluded on purpose. If something looks missing, check this list before adding it back.

The rules live in [.gitignore](.gitignore) and [.gitattributes](.gitattributes). The data rules behind them are in [docs/DATA_GOVERNANCE.md](docs/DATA_GOVERNANCE.md).

## What is excluded, and why

| Excluded | Rule | Why |
|:---|:---|:---|
| Manuscript sources and compiled PDFs | `manuscript/`, `*.pdf` | The publisher owns the accepted and published versions. Readers reach the paper through its DOI. |
| Talk decks | `slides/` | Built on the manuscript; same reason. |
| Local-only material | `_local/` | Holds the legacy code mirror (whose notebooks carry stored outputs from the data), the legacy Drive listings, and the inbox for run reports downloaded from Colab. |
| Data files | `*.pkl`, `*.pickle`, `*.joblib`, `*.npy`, `*.npz`, `*.parquet`, `*.gml`, `*.graphml`, `*.gexf`, `*.jsonl`, `*.ndjson`, `*.zst`, `*.gz`, `*.xz`, `*.xlsx`, `*.bin`, `*.model` | Tweet text, user ids, handles and third-party datasets never enter git. Data lives on Google Drive. |
| Notebook outputs | `*.ipynb filter=nbstripout` | Outputs can carry tweet text, handles and ids. Results come back as aggregate run reports instead. |
| Agent and editor config | `.claude/`, `.vscode/` | Local absolute paths and a personal workflow record. |
| Secrets | `.env` | Tokens and local overrides. |

**JSON and CSV are deliberately not ignored by extension.** Run reports (JSON) and export tables (CSV) are tracked. They are guarded by the run-report schema, which refuses long strings and digit runs of 15 or more (the length of tweet and user ids), and by the housekeeping checks.

**The anonymization key and dictionary** stay in the legacy Drive folder. They are not copied to the new Drive folder and never enter git.

## How to verify the boundary

Against a real path, never by eye:

```bash
git check-ignore -v "manuscript/main.tex"
git check-ignore -v "_local/anything.ipynb"
```

Exit 0 with the matching rule printed means the boundary holds. For `_local/`, the rule printed must come from `.gitignore`; a clone may also ignore it through `.git/info/exclude`, which is local and not shared.

The notebook filter is per clone. `sh setup.sh` installs it; the housekeeping checks catch a notebook committed from a clone that has not.

## Owed while public

Checked on 2026-12-06 before publishing: the housekeeping checks passed, the history was scanned, and this list was read against `.gitignore`. Still owed:

1. Add a `LICENSE` (MIT is the default for academic code; the copyright line carries the authors' legal names). Until then the code is public but not licensed for reuse.
2. **Every pushed commit is published.** Before pushing a run report, export table or figure of a WLF stage, confirm with the data provider that such aggregates may be published, under the terms in the private governance document; its open questions must be answered first.
3. Replace the research-question placeholder in the README, and cite the paper by DOI once it exists.
4. Never put in a tracked file what the private governance document holds: agreement terms, open compliance questions, where keys or identifying data sit in the legacy material.
