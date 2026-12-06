# Comparative analysis

This folder holds the cross-movement analysis for the paper: BLM set beside WLF.

**Its contract.** It reads only the aggregate exports of the two pipelines, `results/blm/exports/` and `results/wlf/exports/`. It never reads either pipeline's Drive data, and it is the only place where the two cases meet.

Comparability does not come from here. It comes from both pipelines calling the same functions in `src/common/`, with the parameters of each call recorded in their run reports. This folder compares what those runs produced.

Nothing else is built here yet.
