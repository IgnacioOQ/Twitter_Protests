# BLM pipeline

The record of what the BLM pipeline does, what has been run, what the numbers are, and what is owed. Update the status block and the answer sheet on every recorded run (see [CLAUDE.md](../CLAUDE.md)).

## Status

**2026-12-05.** Data selected and stage map confirmed by Ignacio. The registry declares every input and every planned output. No stage notebook exists yet; nothing has been run on Colab.

**2026-12-06.** Environment check passed on Colab (`00/00`, run report `results/blm/runs/00-00__20261206T065247Z.json`, commit 1da3bc4, clean): the clone, the Drive mount and the project folder work; 14 inputs declared, 0 present on Drive yet.

**2026-12-06.** The 14 selected files were copied into `BLM/inputs/` on Drive by notebook `00/01` (run report `results/blm/runs/00-01__20261206T072241Z.json`, commit e96d140, clean): 14 of 14 present, 32.3 GB. Whether they may be stored there remains open question 11 in [docs/DATA_GOVERNANCE.md](../docs/DATA_GOVERNANCE.md).

**2026-12-06.** Input census passed (`01/01`, run report `results/blm/runs/01-01__20261206T083232Z.json`, commit e8d5422, clean, full run, 14 of 14 inputs read). The counts match the legacy sanity check and agree across files: 4,595,197 original tweets in every file that holds them, 94,490,419 retweets in both `network_data` and the retweet pickles, 2,024,853 original-tweet authors. Two findings in the Answer sheet: the retweets run to 2020-07-22, and the clustering covers 688,773 of the network's 14,564,206 users.

**2026-12-06.** Stage 02 passed (`02/01`, run report `results/blm/runs/02-01__20261206T085943Z.json`, commit da2b4f6, clean, full run). The network rebuilt by the legacy method has a giant strong component of exactly the 688,773 users of the legacy clustering (`node_sets_match` = 1), so the legacy communities belong to this data. Written to Drive: `retweet_network` (13,328,697 edges) and `community_membership` (688,773 users).

**2026-12-06.** The processing scaffold for BLM is complete: inputs copied and counted, network rebuilt and matched to the legacy communities. Stages 03 to 05 are defined below but not built; they belong to the analysis.

**Owed:** nothing for the scaffold. When the analysis starts: stage 03, the community-day corpora (`03/01`).

## Where the pipeline starts

From the processed files selected on 2026-12-05, listed with their producers in [BLM_LEGACY.md](BLM_LEGACY.md):

- `CoreData/`: the retweet edge list (`network_data`), the original tweets in three versions (`content_data`, `content_data_full`, `content_data_full_v2`), user records (`users_data`), retweet geolocation (`rt_geolocation_data`), and four pickles derived from them;
- the legacy clustering tables (`clustering_all`, `clustering_valid_clusters`, `clustering_valid_subclusters`) and an exogenous US protest-event table (`usa_protest_events`).

**How they were made, and what is not reproduced here.** The tweets were collected with the Twitter API v1.1 streaming endpoint into daily files on local drives. The `BLM Preprocessor` notebooks turned those into `CoreData/`. `network creation and clustering v2` built a weighted retweet network with igraph, partitioned it twice with Leiden (modularity), and wrote the clustering tables. None of these steps can be rerun from this repo; they rest on the legacy code and on data the project does not hold.

**What identifies people.** Every input holds tweet ids, user ids and screen names; most hold tweet text, and some hold real names, bios and locations. Ignacio approved keeping them on 2026-12-05 (Decisions).

**The window.** The legacy analysis covers 2020-01-18 to 2020-07-18, with two marked events: the death of Breonna Taylor (2020-03-13) and the death of George Floyd (2020-05-25).

## Answer sheet

Every number names the run report it came from. Until a new run exists, the legacy number is entered and marked.

| Stage | Quantity | Value | Run report | Notebook | Commit |
|:---|:---|:---|:---|:---|:---|
| 01 inputs | original tweets | 4,595,197 (= the legacy sanity check) | `01-01__20261206T083232Z.json` | `01/01` | e8d5422 |
| 01 inputs | retweets (rows of `network_data`) | 94,490,419 | `01-01__20261206T083232Z.json` | `01/01` | e8d5422 |
| 01 inputs | distinct users (retweeters and authors) / original-tweet authors | 14,564,206 / 2,024,853 (the latter = the legacy sanity check) | `01-01__20261206T083232Z.json` | `01/01` | e8d5422 |
| 01 inputs | dates: original tweets / retweets | 2020-01-13 to 2020-07-18 / 2020-01-18 to 2020-07-22 | `01-01__20261206T083232Z.json` | `01/01` | e8d5422 |
| 01 inputs | geolocated retweets / their users | 156,217 / 88,542 | `01-01__20261206T083232Z.json` | `01/01` | e8d5422 |
| 02 network | major clusters | 4 (distinct `cluster` values in `clustering_valid_clusters`; legacy tables, not recomputed) | `01-01__20261206T083232Z.json` | `01/01` | e8d5422 |
| 02 network | nodes in the legacy clustering / in major clusters / in major subclusters | 688,773 / 570,116 / 172,033 | `01-01__20261206T083232Z.json` | `01/01` | e8d5422 |
| 02 network | why 688,773 of 14,564,206 users | They are the giant strong component of the author-to-retweeter network among the 2,024,853 original-tweet authors, rebuilt by the legacy method: identical to the clustering's node set (`node_sets_match` = 1) | `02-01__20261206T085943Z.json` | `02/01` | da2b4f6 |
| 02 network | nodes / edges / retweets carried, whole author network | 1,680,852 / 23,038,760 / 27,674,466 | `02-01__20261206T085943Z.json` | `02/01` | da2b4f6 |
| 02 network | nodes / edges / retweets carried, giant strong component | 688,773 / 13,328,697 / 16,633,781 (weak component: 1,663,333 nodes) | `02-01__20261206T085943Z.json` | `02/01` | da2b4f6 |
| 02 network | major subclusters (distinct cluster-subcluster pairs) | 28 | `02-01__20261206T085943Z.json` | `02/01` | da2b4f6 |
| 03 corpora | community-day documents | not recorded in the legacy material | | | |
| 04 topics | numbers of topics fitted | 8, 15, 21 (legacy parameters, not results) | | | |
| 05 time series | days in the series | 187: the retweet dates run 2020-01-18 to 2020-07-22, 187 days, which matches the legacy array length (the window stated above ends 2020-07-18) | `01-01__20261206T083232Z.json` | `01/01` | e8d5422 |

## Stages

Each stage reads only selected inputs or an earlier stage's outputs. Methods the WLF pipeline also needs go through `src/common` and are marked **shared**; the functions are named here and written when the stage is built.

### 01 Inputs

- **Purpose.** Prove the copied files are there and readable, and record what they hold before anything uses them.
- **Method.** For each input key: `require()` it, count records, distinct users and distinct tweets, and the earliest and latest date. Counts only; nothing else leaves Drive.
- **Notebook.** `01_inputs/01_input_census.ipynb` (`01/01`).
- **Reads.** All 14 input keys. **Writes.** The run report only.
- **Shared.** The census loop, `src.common.census.count_records` (**shared**). Field names are BLM-specific.

### 02 Network

- **Purpose.** The retweet network and its communities, as in the legacy analysis.
- **Method.** A weighted retweet network built as the legacy notebook built it: nodes are users who wrote an original tweet; an edge runs from author to retweeter, weighted by count, kept only when the retweeter is also an author, self-retweets dropped; no date window (the legacy defines one and never applies it); then the giant **strong** component (igraph's default for `giant()` on a directed graph). Its node set is checked against the 688,773 ids of `clustering_all`. Communities are **taken from the legacy clustering tables, not recomputed** (decision of 2026-12-05). The legacy parameters, recorded for the reader: Leiden with modularity on the weighted graph; major clusters are those with at least 10% of nodes (a legacy code comment says 5%; the code uses 10%); subclusters, from a second Leiden run inside each major cluster, are those with at least 1% of nodes; PageRank is undirected and weighted. No seed was set.
- **Notebook.** `02_network/01_retweet_network.ipynb` (`02/01`).
- **Reads.** `network_data`, `clustering_valid_subclusters`, `clustering_valid_clusters`, `clustering_all`. **Writes.** `retweet_network`, `community_membership`.
- **Shared.** `src.common.networks.retweet_network` and `giant_component` (**shared**; SciPy, no igraph). Joining the legacy tables is BLM-specific.

### 03 Corpora

**Defined, not built.** The processing scaffold stops after stage 02 (decision of 2026-12-06). This stage is specified here so the analysis can start from it; its notebook is written when the analysis begins.

- **Purpose.** The text of each community, by day and week, for topic models.
- **Method.** Original tweets from `content_data` (the file the legacy corpus notebooks read), joined to `community_membership` by author id, grouped by community and day. Retweets are excluded, as in the legacy corpora.
- **Notebook.** `03_corpora/01_community_corpora.ipynb` (`03/01`).
- **Reads.** `content_data`, `community_membership`. **Writes.** `community_day_corpus`.
- **Shared.** Grouping text by group and day, `src.common.text.group_by_day` (**shared**). English tokenisation is BLM-specific.

### 04 Topics

**Defined, not built.** The processing scaffold stops after stage 02 (decision of 2026-12-06). This stage is specified here so the analysis can start from it; its notebook is written when the analysis begins.

- **Purpose.** What each community talked about, over time.
- **Method.** NMF on TF-IDF of the community-day corpus, as in the legacy work: `min_df=0.01`, extra stop words for URL fragments, `init="nndsvd"`, `max_iter=500`, fitted for 8, 15 and 21 topics. Which number the paper uses is not recorded in the legacy material.
- **Notebook.** `04_topics/01_nmf_topics.ipynb` (`04/01`).
- **Reads.** `community_day_corpus`. **Writes.** `nmf_models`, `topic_loadings`.
- **Shared.** None yet. The WLF pipeline's legacy topic models are LDA, not NMF; whether both cases should use one method is an open question for the comparison.

### 05 Time series

**Defined, not built.** The processing scaffold stops after stage 02 (decision of 2026-12-06). This stage is specified here so the analysis can start from it; its notebook is written when the analysis begins.

- **Purpose.** How activity in each cluster moved over the window, and how it relates to street protests.
- **Method.** Daily counts of tweets and retweets per cluster, from `network_data` and `community_membership`; daily protest events from `usa_protest_events`. A vector autoregression across clusters with statsmodels `VAR` at its default lag order, with protests as an exogenous series in some fits, then impulse responses. Days 134 and 135 of the series are treated as missing, as in the legacy code.
- **Notebooks.** `05_timeseries/01_daily_series.ipynb` (`05/01`), `05_timeseries/02_var_impulse.ipynb` (`05/02`).
- **Reads.** `network_data`, `community_membership`, `usa_protest_events`; then `daily_series`. **Writes.** `daily_series`; then `var_results`.
- **Shared.** `src.common.timeseries.daily_counts` and `src.common.timeseries.fit_var` (**shared**).

Inputs no planned stage reads: `content_data_full`, `content_data_full_v2`, `users_data`, `rt_geolocation_data` and the four pickles. They are selected and copied, but nothing depends on them yet.

## Decisions

| Date | Decision | Rejected alternative | By |
|:---|:---|:---|:---|
| 2026-12-05 | The project uses only some of the already-processed data, not the raw collections and not the full datasets. No stage may depend on raw or full data. Only the selected files are copied into the new Drive folder. | Rebuilding from the raw collection, as the legacy `Code/v2/` pipeline does | Ignacio |
| 2026-12-05 | Selected processed files: `CoreData/` and the clustering tables in `NetworksCommunities/` of the legacy folder "BLM Twitter Code Repository". | The corpora, hashtag matrices or topic models as starting points | Ignacio |
| 2026-12-05 | **Approved in writing:** keep the selection although every file in it identifies people (ids, screen names, text). | Narrowing to files without identifiers | Ignacio |
| 2026-12-05 | Stage map: 01 inputs, 02 network, 03 corpora, 04 topics, 05 time series. | Network and time series only | Ignacio |
| 2026-12-05 | Communities are taken from the legacy clustering tables, not recomputed. | Rerunning Leiden with a fixed seed | Ignacio |
| 2026-12-05 | No stage for dictionary analysis (LIWC, moral foundations), geolocation, or the emoji and hashtag classifiers. | A stage for each | Ignacio |
| 2026-12-06 | The processing scaffold stops after stage 02. Stages 03 to 05 stay defined in this document and are built when the analysis starts. | Building all five stages now | Ignacio |
| 2026-12-06 | The retweet network is written as a Parquet edge list (`retweet_network_edges.parquet`: author, retweeter, weight). | GraphML, several GB of XML at this size | Ignacio |

## Runs owed

| Run | Notebook | Why |
|:---|:---|:---|
| Community-day corpora | `notebooks/03_corpora/01_community_corpora.ipynb` (not built; analysis) | Stage 03; reads `content_data` and `community_membership`. |

## Copy list

The exact files Ignacio copies from the legacy folder into `My Drive/Colab Projects/Twitter Protests/BLM/`. The selected processed files and nothing else. The registry keys are the same as in `src/blm/paths.py` and in the table in `docs/DATA_GOVERNANCE.md`.

| Registry key | Legacy file (folder "BLM Twitter Code Repository") | Destination under `BLM/` |
|:---|:---|:---|
| `network_data` | `CoreData/network_data.csv` | `inputs/CoreData/network_data.csv` |
| `content_data` | `CoreData/content_data` | `inputs/CoreData/content_data` |
| `content_data_full` | `CoreData/content_data_full` | `inputs/CoreData/content_data_full` |
| `content_data_full_v2` | `CoreData/content_data_full_v2` | `inputs/CoreData/content_data_full_v2` |
| `users_data` | `CoreData/users_data` | `inputs/CoreData/users_data` |
| `rt_geolocation_data` | `CoreData/rt_geolocation_data` | `inputs/CoreData/rt_geolocation_data` |
| `tweet_retweet` | `CoreData/tweet_retweet.pickle` | `inputs/CoreData/tweet_retweet.pickle` |
| `tweet_retweet_v2` | `CoreData/tweet_retweet_v2.pickle` | `inputs/CoreData/tweet_retweet_v2.pickle` |
| `tweet_data_points` | `CoreData/tweet_data_points.pickle` | `inputs/CoreData/tweet_data_points.pickle` |
| `author_stats_dict` | `CoreData/author_stats_dict.pickle` | `inputs/CoreData/author_stats_dict.pickle` |
| `clustering_all` | `NetworksCommunities/clustering_all.csv` | `inputs/NetworksCommunities/clustering_all.csv` |
| `clustering_valid_clusters` | `NetworksCommunities/clustering_valid_clusters.csv` | `inputs/NetworksCommunities/clustering_valid_clusters.csv` |
| `clustering_valid_subclusters` | `NetworksCommunities/clustering_valid_subclusters.csv` | `inputs/NetworksCommunities/clustering_valid_subclusters.csv` |
| `usa_protest_events` | `NetworksCommunities/USA_2020_2021_Feb12.csv` | `inputs/NetworksCommunities/USA_2020_2021_Feb12.csv` |

**Hand-over.** Notebook `00/01` (`notebooks/00_setup/01_copy_inputs.ipynb`) makes the copy on Colab, Drive to Drive. It finds the legacy folder by name within four levels of the top of the owner's Drive, creates the destination folders, and copies each file above, reading the legacy folder only. Run it first as it is (`SMOKE_TEST = True`: a dry run that checks every source), then with `SMOKE_TEST = False`. Its run report is the record of the copy; cite it here with the date.

- Drive folder created: 2026-12-06.
- Files copied: 2026-12-06, by notebook `00/01`, 14 of 14 (run report `results/blm/runs/00-01__20261206T072241Z.json`).

## Drive tree

Generated from the registry in `src/blm/paths.py`; do not edit by hand. Each file carries the notebook that writes it in brackets.

<!-- drive-tree:begin (generated by tools/render_drive_tree.py) -->
```text
BLM/
├── inputs/
│   ├── CoreData/
│   │   ├── network_data.csv                         [legacy copy]
│   │   ├── content_data                             [legacy copy]
│   │   ├── content_data_full                        [legacy copy]
│   │   ├── content_data_full_v2                     [legacy copy]
│   │   ├── users_data                               [legacy copy]
│   │   ├── rt_geolocation_data                      [legacy copy]
│   │   ├── tweet_retweet.pickle                     [legacy copy]
│   │   ├── tweet_retweet_v2.pickle                  [legacy copy]
│   │   ├── tweet_data_points.pickle                 [legacy copy]
│   │   └── author_stats_dict.pickle                 [legacy copy]
│   └── NetworksCommunities/
│       ├── clustering_all.csv                       [legacy copy]
│       ├── clustering_valid_clusters.csv            [legacy copy]
│       ├── clustering_valid_subclusters.csv         [legacy copy]
│       └── USA_2020_2021_Feb12.csv                  [legacy copy]
├── data/
│   ├── 02_network/
│   │   ├── retweet_network_edges.parquet            [02/01]
│   │   └── community_membership.csv                 [02/01]
│   ├── 03_corpora/
│   │   └── community_day_corpus.parquet             [03/01]
│   ├── 04_topics/
│   │   └── topic_loadings_by_community_day.parquet  [04/01]
│   └── 05_timeseries/
│       ├── daily_series_by_cluster.csv              [05/01]
│       └── var_results/                             [05/02]
├── models/
│   └── 04_topics/                                   [04/01]
└── runs/                                            [every notebook]
```
<!-- drive-tree:end -->

## Legacy to new

The legacy inventory is [BLM_LEGACY.md](BLM_LEGACY.md); the legacy code is mirrored locally, untracked, in `_local/legacy/blm/`.

| Legacy notebook or file | New notebook or registry key | Note |
|:---|:---|:---|
| `CoreData/*`, `NetworksCommunities/*.csv` | the 14 input keys | copied, not reproduced |
| `NetworksCommunities/network creation and clustering v2` | `02/01` | network rebuilt; communities taken from its output tables |
| `Code/Content Processor - CommunitiesandSubcommunities` | `03/01` | |
| `Topic Modeling/topic model preprocessor`, `topic model production further analyses` | `04/01` | |
| `NetworksCommunities/timeseries and impulse v2` | `05/01`, `05/02` | |
| `VAR/VAR and topic models (subcluster)` | not ported | subcluster topic series; not in the stage map |
