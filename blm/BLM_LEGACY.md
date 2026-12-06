# BLM legacy inventory

What the legacy BLM material is, which of it the project uses, and where each used file came from. Written 2026-12-05 by reading the code cells of the local mirror (outputs were not read) and the saved listing of the Drive folders.

**Sources.** Drive folder "BLM Twitter Code Repository" (the full project) and the `BLM/Code` subfolder of "Iran Twitter" (a partial copy). The code is mirrored, untracked, in `_local/legacy/blm/code_repository/` and `_local/legacy/blm/iran_twitter_blm_copy/`; the folder listings are in `_local/legacy/drive_listings/`. Paths below are relative to "BLM Twitter Code Repository" unless marked *(Iran Twitter copy)*. Data folders were not downloaded and are known only from the listing; no file contents were inspected.

## The selection

**Decided by Ignacio on 2026-12-05:** the project uses `CoreData/` and the clustering tables in `NetworksCommunities/`. He approved, on the same date, keeping the selection although every file in it identifies people (below). Whether these files may be stored on the new Drive folder is open question 11 in [docs/DATA_GOVERNANCE.md](../docs/DATA_GOVERNANCE.md).

**Correction to the reason given for the choice.** The selection was proposed on the grounds that the numbered `Code/v2/` pipeline reads these files. It does not: `Code/v2/` rebuilds everything from the raw daily files and its own intermediates (`node_info_dict.csv`, `J rebuild`, `uid_to_tweets.json`). `CoreData/` and the clustering tables are read by the older working notebooks in `Code/`, `NetworksCommunities/`, `Topic Modeling/` and `VAR/`, listed below.

## The selected data

All fields named are from the code that writes the file. "Identifies people" lists what makes a record traceable to a person or a tweet.

| File (Drive path) | What it is | Written by | From | Identifies people |
|:---|:---|:---|:---|:---|
| `CoreData/network_data.csv` | Retweet edge list, one row per retweet: `RT_ID, RT_Author_Name, RT_Author_ID, RT_Date, TW_ID, TW_Author_Name, TW_Author_ID, TW_Date` | `Code/BLM Preprocessor - MAIN IGNACIO ALL + BIOS.ipynb` (writes to `../CoreData/`); the same file is also written by `MAIN` and `MAIN CVK` | raw daily `.tar.gz` collection files on local Windows drives | tweet ids, user ids, screen names |
| `CoreData/content_data` | One JSON record per original tweet: tweet id, author screen name and id, date, text, hashtags, URLs | `Code/BLM Preprocessor - MAIN.ipynb` (also `MAIN CVK`) | raw collection | tweet ids, user ids, screen names, tweet text |
| `CoreData/content_data_full` | Content records with author profile fields, by its readers' use | producer not found in the legacy code (its readers treat it as the predecessor of `content_data_full_v2`) | | as `content_data_full_v2`, presumably |
| `CoreData/content_data_full_v2` | `content_data` plus author real name, bio, location, follower and friend counts, creation date, verification | `Code/BLM Preprocessor - MAIN IGNACIO ALL + BIOS.ipynb` (its last call runs `content=True`; the filter to clustered users is commented out) | raw collection | tweet ids, user ids, screen names, real names, bios, self-reported locations, tweet text |
| `CoreData/users_data` | One record per user: id, screen name, verification, followers, friends, location, creation date, bio | `Code/BLM Preprocessor - MAIN.ipynb` (`ALL + BIOS` writes `users_data_full` instead, not on Drive) | raw collection | user ids, screen names, bios, locations |
| `CoreData/rt_geolocation_data` | Retweets with geodata: retweet id, screen name, user id, timestamp, coordinates or place and country | `Code/BLM Preprocessor - MAIN.ipynb` and `ALL + BIOS` | raw collection | tweet ids, user ids, screen names, precise coordinates |
| `CoreData/tweet_retweet.pickle`, `CoreData/tweet_retweet_v2.pickle` | Original tweet id → list of (retweeting user id, date) | `Code/Bios Preprocessing.ipynb` | `network_data.csv` | tweet ids, user ids |
| `CoreData/tweet_data_points.pickle` | Content records keyed by tweet id, with their retweets | `Code/Bios Preprocessing.ipynb` | `content_data_full`, `tweet_retweet.pickle` | as `content_data_full` |
| `CoreData/author_stats_dict.pickle` | Per author: creation date, retweet counts, dates, verification, screen name, name, bio, follower and friend counts, location | `Code/Bios Preprocessing.ipynb` | `tweet_data_points.pickle` | user ids, screen names, real names, bios, locations |
| `NetworksCommunities/clustering_all.csv` | Every node of the retweet network: `id, name, cluster, subcluster, is_major, is_minor, pagerank` (two rounds of Leiden clustering) | `NetworksCommunities/network creation and clustering v2.ipynb` | `network_data.csv` (read from a local Dropbox copy) | user ids, screen names |
| `NetworksCommunities/clustering_valid_clusters.csv` | The same, nodes in major clusters only | same | same | user ids, screen names |
| `NetworksCommunities/clustering_valid_subclusters.csv` | The same, nodes in major clusters and major subclusters only; the community table most notebooks read | same | same | user ids, screen names |
| `NetworksCommunities/USA_2020_2021_Feb12.csv` | Exogenous daily protest-event data for the United States, by its name and its use as `df_exog` in the time-series notebooks | producer not found in the legacy code (an external dataset) | | not established; contents not inspected |

## The notebooks that matter

Every legacy file that writes a selected file or reads one. "Reference" names the version a port should follow; it was chosen by comparing code cells, not file dates.

### Producers

| Notebook | What it does | Reads | Writes | Status |
|:---|:---|:---|:---|:---|
| `Code/BLM Preprocessor - MAIN IGNACIO ALL + BIOS.ipynb` | Streams the raw `.tar.gz` collection and writes the network, content, users and geolocation files; a `preprocess(network, content, users, geolocation)` switch picks which | raw collection on `E:/police/` and `F:/`; `clustering_valid_subclusters.csv` (loaded, but the filter that would use it is commented out) | `network_data.csv`, `content_data_full_v2`, `users_data_full`, `rt_geolocation_data` into `CoreData/` | **reference** for `network_data.csv`, `content_data_full_v2`, `rt_geolocation_data` |
| `BLM/Code/0_BLM Preprocessor - MAIN IGNACIO ALL + BIOS.ipynb` *(Iran Twitter copy)* | identical code to the above | | | superseded by the above (identical) |
| `Code/BLM Preprocessor - MAIN.ipynb` | Earlier version of the same: no author profile fields in content; writes to the working folder | raw collection | `network_data.csv`, `content_data`, `users_data`, `rt_geolocation_data` | **reference** for `content_data` and `users_data`; otherwise superseded by `ALL + BIOS` (71 differing lines) |
| `Code/BLM Preprocessor - MAIN CVK.ipynb` | Earliest version, with a collaborator's local Mac paths | raw collection | `network_data.csv`, `content_data` | superseded by `MAIN` (413 differing lines) |
| `Code/BLM Preprocessor - MAIN IGNACIO-BIOS.ipynb` | Variant that builds an author bio dictionary | raw collection, `clustering_valid_subclusters.csv` | `author_dictionary_BIOS.pickle` (not selected) | reader of a selected file; not a reference |
| `Code/Bios Preprocessing.ipynb` | Builds tweet → retweets maps and per-author statistics | `content_data_full`, `network_data.csv` | `tweet_retweet.pickle`, `tweet_retweet_v2.pickle`, `tweet_data_points.pickle`, `author_stats_dict.pickle` | **reference** |
| `BLM/Code/To Clean Code/Copy of Bios Preprocessing.ipynb` *(Iran Twitter copy)* | identical code | | | superseded (identical) |
| `NetworksCommunities/network creation and clustering v2.ipynb` | Builds the retweet network from `network_data.csv`, runs two rounds of Leiden clustering, ranks nodes by PageRank | `network_data.csv` | `clustering_all.csv`, `clustering_valid_clusters.csv`, `clustering_valid_subclusters.csv`, and pickles `tweeters`, `id_to_name`, `H`, `J`, `L` | **reference** |
| `BLM/Code/To Clean Code/Copy of network creation and clustering v2.ipynb` *(Iran Twitter copy)* | identical code | | | superseded (identical) |
| `NetworksCommunities/network creation and clustering.ipynb` | First version: one clustering table | `network_data.csv` | `clustering.csv` (not on Drive) | superseded by `v2` (252 differing lines) |
| `BLM/Code/To Clean Code/Copy of network creation and clustering.ipynb` *(Iran Twitter copy)* | copy of the first version | | | superseded |

### Readers

| Notebook | What it does | Reads (selected) | Writes | Status |
|:---|:---|:---|:---|:---|
| `Code/0_New_Sanity_Check.ipynb` | Sanity checks over the core files | `content_data_full`, `users_data`, `tweet_data_points.pickle`, `tweet_retweet_v2.pickle`, `author_stats_dict.pickle` | `pruned_retweet_dict` | reference sanity check |
| `BLM/Code/1_Sanity_Check.ipynb` *(Iran Twitter copy)* | Later sanity check, also over `content_data_full_v2` | the above plus `content_data_full_v2` | | differs from `0_New_Sanity_Check` (279 lines); both kept as references for their files |
| `Code/0_Sanity_Check - needs adapting.ipynb` | Earliest sanity check, Windows paths into `BackupData/` | `content_data` (backup copy) | `pruned_retweet_dict` | superseded, by its own name |
| `Code/Content Processor - CommunitiesandSubcommunities.ipynb` | Writes the daily and weekly text corpora by community and subcommunity (`Corpus/ByCom&Subcom/`, `Corpus/ByCommunity/`) | `content_data`, `clustering_valid_subclusters.csv` | corpora | **reference** for the community corpora |
| `BLM/Code/To Clean Code/Content Processor - CommunitiesandSubcommunities.ipynb` *(Iran Twitter copy)* | identical code | | | superseded (identical) |
| `Code/Content Processor - For Collaboration.ipynb` | Variant writing corpora by time for collaborators | same | `Corpus/ByTime/` | variant; reference for the time corpora |
| `Code/Content Processor - For Dendrograms.ipynb` | Variant writing the dendrogram corpora | same | `Corpus/ForDendrograms/` | variant; reference for the dendrogram corpora |
| `Code/Hashtag Processor - Adjacency Matrix by Community.ipynb` | Hashtag dictionaries and hashtag-by-community adjacency matrices | `content_data` (backup copy), `clustering_valid_subclusters.csv` | `HasthagsEmojis/` matrices and pickles | reference |
| `Code/Classifiers/Content Processor Hashtags, Emojis, Text.ipynb` | Builds the author dictionary the author classifiers use | `content_data`, `clustering_valid_subclusters.csv` | `author_test_dictionary.pickle` | reference |
| `Code/Classifiers/Colins Data.ipynb` | Merges emoji statistics with communities | `content_data`, `clustering_valid_subclusters.csv`, `emoji_for_ignacio.csv` | | exploratory |
| `Code/Classifiers/cvk emoji retweet stats.ipynb` | Emoji and retweet statistics per community | `content_data`, `network_data.csv`, `clustering_valid_subclusters.csv` (local Dropbox paths) | emoji and retweet dictionaries | reference |
| `Code/Classifiers/cvk emoji retweet stats-Ignacios Duplicate.ipynb` | duplicate, adapted paths | same | same | superseded (54 differing lines, paths) |
| `Code/Classifiers/cvk emoji and network properties.ipynb` | Emoji use against network position | `clustering_valid_subclusters.csv` and the emoji dictionaries | `emoji_for_ignacio.csv` | reference |
| `Code/Classifiers/cvk emoji and network properties-Ignacios Duplicate.ipynb` | duplicate, adapted paths | also `content_data` | same | superseded (27 differing lines) |
| `Code/Geolocation Plotting.ipynb` | Plots retweet geolocations | `rt_geolocation_data` | | exploratory |
| `Code/geoparser.py` | Turns geolocation records into coordinates | `rt_geolocation_data` | `geocoords-full.csv` (`Geo/`) | reference for `Geo/` |
| `NetworksCommunities/timeseries and impulse v2.ipynb` | Daily tweet and retweet series per cluster; vector autoregression and impulse response against exogenous protest data | `clustering_valid_clusters.csv`, `network_data.csv`, `USA_2020_2021_Feb12.csv` | `rt_by_day`, `tweets_by_day` | reference |
| `BLM/Code/To Clean Code/Copy of timeseries and impulse v2.ipynb` *(Iran Twitter copy)* | identical code | | | superseded (identical) |
| `Topic Modeling/topic model preprocessor.ipynb` | Prepares per-author and per-cluster-day documents for NMF topic models | `content_data`, `clustering_valid_clusters.csv`, `network_data.csv` | `processed_by_author_id`, `cluster_by_day_preprocessed_dict`, `author_retweet_counts` | reference |
| `Topic Modeling/topic model production further analyses .ipynb` | Fits and analyses the NMF models | `content_data`, `clustering_valid_clusters.csv` and the preprocessor's outputs | `Topic Modeling/models/` | reference |
| `VAR/VAR and topic models (subcluster).ipynb` | Vector autoregression of subcluster topic series against exogenous protest data | `clustering_valid_subclusters.csv`, `USA_2020_2021_Feb12.csv`, subcluster topic files | | reference |

## Everything else

### Code files outside the project's data scope or exploratory

| File | What it is | Status |
|:---|:---|:---|
| `Code/A_Dendrograms.ipynb` | dendrograms from LIWC output; reads `LIWC for dendrogram.csv` | exploratory |
| `Code/BLM_Preprocessor_Outlier_Check.ipynb` | checks the raw collection's file distribution; writes `distribution_file.csv` | outside the project's data scope |
| `Code/Classifiers/Hashtags, Emojis, Text Classifiers - DNN,RNN,LSTM (Normalized No K-Pop).ipynb` | neural author classifiers on the derived author dictionary; reads `author_test_dictionary.pickle` | exploratory |
| `Code/Classifiers/Hashtags, Emojis, Text SCIKIT Classifiers (Non Normalized W K-Pop).ipynb` | scikit-learn author classifiers; reads `author_test_dictionary.pickle` | exploratory |
| `Code/Classifiers/Hashtags, Emojis, Text SCIKIT Classifiers (Normalized No K-Pop).ipynb` | scikit-learn author classifiers; reads `author_test_dictionary.pickle` | exploratory |
| `Code/Classifiers/Hashtags, Emojis, Text SCIKIT Classifiers (Normalized With K-Pop).ipynb` | scikit-learn author classifiers; reads `author_test_dictionary.pickle` | exploratory |
| `Code/Sentiment_Analysis_pruned.ipynb` | community sentiment scores; reads `pruned_retweet_dict`, `super_corpus.txt`; writes `community_scores.pkl` | exploratory |
| `Code/_misc_hashtagvalidator.py` | hashtag validation helper | exploratory |
| `Code/emojiparser.py` | emoji parser; writes `emoji-full.csv` | exploratory |
| `Code/emojiparserv2.py` | emoji parser v2; writes emoji adjacency matrices | exploratory |
| `Code/emojiparserv2-by Community.py` | identical code to `emojiparserv2.py` | exploratory |
| `Code/hashtagparser.py` | hashtag parser; writes `hashtag_histo.csv`, `hashtag_headers.pickle` | exploratory |
| `Code/hashtagparserv2.py` | hashtag parser v2; writes hashtag adjacency matrices | exploratory |
| `Code/looping test.ipynb` | test of the preprocessing loop over the raw files | outside the project's data scope |
| `Code/network exploration-v2 hierarchy.ipynb` | exploration of the cluster hierarchy by week | exploratory |
| `Code/v2/0 notes on code and preprocessing.ipynb` | notes for the v2 pipeline (no code cells) | outside the project's data scope |
| `Code/v2/1 process network information.ipynb` | v2 step 1: retweet network from the raw files; writes `node_info_dict.csv`, `J rebuild` | outside the project's data scope |
| `Code/v2/2 build content dicts.ipynb` | v2 step 2: tweets per user from the raw files; writes `uid_to_tweets.json` | outside the project's data scope |
| `Code/v2/2 build content dicts (1).ipynb` | identical code to the above | outside the project's data scope |
| `Code/v2/3 preprocess content by day for topic models.ipynb` | v2 step 3: writes `processed_tweets.csv` | outside the project's data scope |
| `Code/v2/4 build gephi network for visualization.ipynb` | v2 step 4: network for Gephi | outside the project's data scope |
| `Code/v2/5 build and select topic models.ipynb` | v2 step 5: LDA models by author-day | outside the project's data scope |
| `Code/v2/6 analyze topic models.ipynb` | v2 step 6: topic analysis against an external US protest-event file | outside the project's data scope |
| `Code/v2/7 build timeseries by cluster for timeseries analysis.ipynb` | v2 step 7: cluster time series from the raw files | outside the project's data scope |
| `Code/v2/8 timeseries analysis.ipynb` | v2 step 8: time-series analysis | outside the project's data scope |
| `Geo/creosote.js` | geovisualisation helper | exploratory |
| `Geo/geo_pearson_stats.py` | geographic correlation statistics | exploratory |
| `BLM/Code/To Clean Code/Copy of A_Dendrograms.ipynb` *(Iran Twitter copy)* | identical to `Code/A_Dendrograms.ipynb` | exploratory |
| `BLM/Code/To Clean Code/Copy of Sentiment_Analysis_pruned.ipynb` *(Iran Twitter copy)* | identical to `Code/Sentiment_Analysis_pruned.ipynb` | exploratory |

### Data folders not selected

| Folder | What it is | Status |
|:---|:---|:---|
| `Corpus/` | about 4,200 text corpora (daily and weekly; by time, community and subcommunity), emoji and hashtag corpora, author dictionaries for the neural classifiers; derived from `content_data` and the clustering tables | outside the project's data scope |
| `HasthagsEmojis/` | hashtag and author adjacency matrices, emoji tables | outside the project's data scope |
| `Topic Modeling/` | saved NMF models and intermediate files | outside the project's data scope |
| `Geo/` | geocoordinate tables and a Tableau workbook | outside the project's data scope |
| `BackupData/`, `Backup Data/` | older copies of the core files and three corpora | outside the project's data scope |
| `.ipynb_checkpoints/` | nine checkpoint copies of notebooks | outside the project's data scope |

Drive folder "BLM Twitter" holds paper material (draft, meeting notes, reviewer comments, classifier scores, LIWC output, four plots) and no code; it is outside this inventory.

## What cannot be rerun

This repo does not reproduce any step that made the selected files. As far as the legacy code shows:

1. Tweets were collected with the Twitter API v1.1 streaming endpoint and stored as daily `.tar.gz` files on local Windows drives (`E:/police/`, `F:/`). Not on Drive; not tracked by this project.
2. `BLM Preprocessor - MAIN` and then `MAIN IGNACIO ALL + BIOS` read those files and wrote `network_data.csv`, `content_data`, `content_data_full_v2`, `users_data` and `rt_geolocation_data`. `content_data_full` has no producer in the code.
3. `Bios Preprocessing` derived the four pickles from `content_data_full` and `network_data.csv`.
4. `network creation and clustering v2` derived the three clustering tables from `network_data.csv`, read from a collaborator's Dropbox copy.
5. `USA_2020_2021_Feb12.csv` came from outside the code.

Steps 2 to 4 are deterministic from their inputs except the Leiden clustering in step 4, which depends on the library's random state; no seed is set in the code.

## Scan of the notebooks that matter

Code cells of every file above were scanned for credentials, tokens, email addresses, handles and tweet text written as literals. **No finding.** (The pattern `geokey = '...'` in the two `MAIN` preprocessors is a field name, not a key.) Stored outputs were not read; most of these notebooks carry them, and the executed copies stay out of git.

## Counts

61 legacy BLM code files, recounted from the local mirror and checked against the saved listing: 52 in "BLM Twitter Code Repository" (`Code/` 17 notebooks and 7 scripts, `Code/v2/` 10, `Code/Classifiers/` 10, `NetworksCommunities/` 3, `Topic Modeling/` 2, `VAR/` 1, `Geo/` 2) and 9 in the Iran Twitter copy. 32 appear under "The notebooks that matter" and 29 under "Everything else". 14 selected files: 10 in `CoreData/`, 4 in `NetworksCommunities/`.
