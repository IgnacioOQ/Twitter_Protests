#!/usr/bin/env bash
#
# housekeeping-checks.sh: the deterministic checks of HOUSEKEEPING.md in one run.
# Each check guards one of the repo's commitments: independence of the two
# pipelines, separation of code and data, re-entry, and traceability.
#
# COVERS (all [gate]):
#   boundary       canary paths ignored (the _local/ match from .gitignore);
#                  no tracked file of an ignored data extension; none over 5 MB
#   notebooks      tools/check_notebooks.py on every tracked notebook
#   independence   blm never mentions src.wlf, wlf never mentions src.blm,
#                  src/common mentions neither
#   registry_docs  tools/render_drive_tree.py --check for both pipeline documents
#   aggregates     every results/*/runs/*.json passes the run-report schema;
#                  no tracked file under results/ holds a 15+ digit run
#                  (a run report's commit hash is exempt: it is checked exactly)
#   drive_links    no tracked file holds a Google Drive, Docs or Colab-Drive link
#   figures        every file in results/*/figures/ has a MANIFEST.md row,
#                  and every row names a file that exists
#   unit_tests     python -m unittest discover -s tests
# DOES NOT COVER: reading the previous Latest Report and comparing counts;
#   whether the documents are true (status blocks, answer sheets, README);
#   whether notebooks run on Colab; writing the Latest Report.
# NEVER RUNS: git push, anything that writes to Drive or GitHub.
#
# Every check passes on an empty set (no notebooks, no run reports, no figures).
# Exit code: 0 if and only if every check passes.

set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.." || { echo "FATAL: cannot cd to repo root"; exit 2; }

if [ -x .venv/bin/python ]; then PY=.venv/bin/python; else PY=python3; fi

FAILED=0; SUMMARY=""
record() { SUMMARY+="$(printf '%-14s %-5s %s' "$1" "$2" "$3")"$'\n'; [ "$2" = FAIL ] && FAILED=1; return 0; }
hdr()    { printf '\n========== %s ==========\n' "$1"; }

# ---------------------------------------------------------------------------
hdr "boundary"
problems=0
canaries=(manuscript/main.tex paper.pdf slides/talk.key _local/x.ipynb _local/inbox/r.json
  x.pkl x.pickle x.joblib x.npy x.npz x.parquet x.gml x.graphml x.gexf
  x.jsonl x.ndjson x.zst x.gz x.xz x.xlsx x.bin x.model .claude/x .vscode/x .env)
for path in "${canaries[@]}"; do
  if ! out=$(git check-ignore -v --no-index "$path"); then
    echo "not ignored: $path"; problems=$((problems + 1))
  elif [ "${path%%/*}" = "_local" ] && [ "${out%%:*}" != ".gitignore" ]; then
    echo "_local/ ignored by ${out%%:*}, not by .gitignore: $path"; problems=$((problems + 1))
  fi
done
data_ext='\.(pkl|pickle|joblib|npy|npz|parquet|gml|graphml|gexf|jsonl|ndjson|zst|gz|xz|xlsx|bin|model|pdf)$'
tracked_data=$(git ls-files | grep -E "$data_ext")
if [ -n "$tracked_data" ]; then echo "tracked data files:"; echo "$tracked_data"; problems=$((problems + 1)); fi
large=$(git ls-files -z | "$PY" -c '
import os, sys
for p in sys.stdin.read().split("\0"):
    if p and os.path.isfile(p) and os.path.getsize(p) > 5 * 1024 * 1024:
        print(p)')
if [ -n "$large" ]; then echo "tracked files over 5 MB:"; echo "$large"; problems=$((problems + 1)); fi
[ "$problems" -eq 0 ] && record boundary PASS "${#canaries[@]} canaries ignored; no tracked data, none over 5 MB" \
                      || record boundary FAIL "$problems problem(s)"

# ---------------------------------------------------------------------------
hdr "notebooks"
out=$("$PY" tools/check_notebooks.py 2>&1); rc=$?
printf '%s\n' "$out" | grep -v '^ok ' | tail -20
[ "$rc" -eq 0 ] && record notebooks PASS "$(printf '%s\n' "$out" | tail -1)" \
                || record notebooks FAIL "$(printf '%s\n' "$out" | tail -1)"

# ---------------------------------------------------------------------------
hdr "independence"
cross=$( { git grep -nE 'src\.wlf' -- blm src/blm
           git grep -nE 'src\.blm' -- wlf src/wlf
           git grep -nE 'src\.(blm|wlf)' -- src/common; } 2>/dev/null )
if [ -z "$cross" ]; then
  record independence PASS "no cross-pipeline mention"
else
  printf '%s\n' "$cross"; record independence FAIL "$(printf '%s\n' "$cross" | wc -l | tr -d ' ') mention(s)"
fi

# ---------------------------------------------------------------------------
hdr "registry_docs"
ok=0
for pair in "blm blm/BLM_PIPELINE.md" "wlf wlf/WLF_PIPELINE.md"; do
  set -- $pair
  "$PY" tools/render_drive_tree.py "$1" --check "$2" || ok=1
done
[ "$ok" -eq 0 ] && record registry_docs PASS "both Drive trees match their registries" \
                || record registry_docs FAIL "a Drive tree differs; see above"

# ---------------------------------------------------------------------------
hdr "aggregates"
out=$(git ls-files -z -- results | "$PY" -c '
import json, re, sys
from pathlib import Path
from src.common import run_report
digits = re.compile(r"\d{15,}")
bad = reports = 0
for name in sys.stdin.read().split("\0"):
    if not name or not Path(name).is_file():
        continue
    path = Path(name)
    text = path.read_text(errors="replace")
    if path.parent.name == "runs" and path.suffix == ".json":
        reports += 1
        problems = [] if run_report.FILENAME.match(path.name) else ["filename does not match <NN-NN>__<stamp>.json"]
        try:
            report = json.loads(text)
            problems += run_report.validate(report)
            declared = report.get("pipeline") if isinstance(report, dict) else None
            if declared != path.parts[1]:
                problems.append(f"pipeline {declared!r} in results/{path.parts[1]}/")
            if isinstance(report, dict):
                report.pop("commit", None)
                text = json.dumps(report)
        except json.JSONDecodeError as error:
            problems.append(f"not JSON: {error}")
        for problem in problems:
            print(f"{name}: {problem}"); bad += 1
    if digits.search(text):
        print(f"{name}: holds a run of 15+ digits"); bad += 1
print(f"{reports} run report(s) checked, {bad} problem(s)")
sys.exit(1 if bad else 0)
' 2>&1); rc=$?
printf '%s\n' "$out" | tail -20
[ "$rc" -eq 0 ] && record aggregates PASS "$(printf '%s\n' "$out" | tail -1)" \
                || record aggregates FAIL "$(printf '%s\n' "$out" | tail -1)"

# ---------------------------------------------------------------------------
hdr "drive_links"
links=$(git grep -nIE 'drive\.google\.com|docs\.google\.com/[a-z]+/d/|colab\.research\.google\.com/drive/' 2>/dev/null)
if [ -z "$links" ]; then
  record drive_links PASS "no Drive link in tracked files"
else
  printf '%s\n' "$links"; record drive_links FAIL "$(printf '%s\n' "$links" | wc -l | tr -d ' ') link(s)"
fi

# ---------------------------------------------------------------------------
hdr "figures"
out=$("$PY" -c '
import re
from pathlib import Path
bad = figures = 0
for pipeline in ("blm", "wlf"):
    base = Path("results") / pipeline
    manifest = base / "MANIFEST.md"
    rows = []
    if manifest.is_file():
        for line in manifest.read_text().splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if line.startswith("|") and cells and cells[0] not in ("Figure file", "") and not re.match(r"^:?-+:?$", cells[0]):
                rows.append(cells[0].strip("`"))
    files = sorted(p.name for p in (base / "figures").glob("*") if p.is_file() and p.name != ".gitkeep")
    figures += len(files)
    for name in files:
        if name not in rows:
            print(f"{base}/figures/{name}: no row in {manifest}"); bad += 1
    for name in rows:
        if name not in files:
            print(f"{manifest}: row names {name}, which is not in {base}/figures/"); bad += 1
print(f"{figures} figure(s), {bad} problem(s)")
raise SystemExit(1 if bad else 0)
' 2>&1); rc=$?
printf '%s\n' "$out" | tail -20
[ "$rc" -eq 0 ] && record figures PASS "$(printf '%s\n' "$out" | tail -1)" \
                || record figures FAIL "$(printf '%s\n' "$out" | tail -1)"

# ---------------------------------------------------------------------------
hdr "unit_tests"
out=$("$PY" -m unittest discover -s tests -t . 2>&1); rc=$?
printf '%s\n' "$out" | grep -E '^(Ran|OK|FAILED|ERROR|FAIL)' | tail -10
count=$(printf '%s\n' "$out" | grep -E '^Ran ' | tail -1)
[ "$rc" -eq 0 ] && record unit_tests PASS "${count:-ran}, OK" \
                || record unit_tests FAIL "${count:-did not run}, $(printf '%s\n' "$out" | tail -1)"

# ---------------------------------------------------------------------------
hdr "SUMMARY"
printf 'python: %s\n' "$PY"
printf '%s' "$SUMMARY"
[ "$FAILED" -eq 0 ] && { echo "OVERALL: PASS"; exit 0; } || { echo "OVERALL: FAIL"; exit 1; }
