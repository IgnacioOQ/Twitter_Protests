# Data governance

What data this project uses, where it lives, under what terms, and what may never leave Drive. Written 2026-12-05 from the legacy documents; the terms of access and the open questions are kept privately (Terms and open questions).

## The two datasets

| | BLM | WLF |
|:---|:---|:---|
| Movement | Black Lives Matter | Women, Life, Freedom (Iran, 2022) |
| Source | Collected with the Twitter API v1.1 streaming endpoint | The Mahsa Amini Corpus (MAC), held at the University of Southern California |
| Language | | Persian |
| Period | | August to December 2022, analysed as a before window and an after window |

Empty cells are not yet established from the legacy material; each pipeline's legacy inventory fills them.

## Data scope (decided 2026-12-05)

The project uses **only some of the already-processed data**, not the raw collections and not the full datasets. Consequences:

- Only the selected processed files are copied into the new Drive project folder. Nothing else is.
- No stage of either pipeline may depend on raw or full data.
- The steps that produced the selected files cannot be rerun from this repo. Their description rests on the legacy code (mirrored locally in `_local/legacy/`, not tracked) and the legacy notes.
- Where the raw and full data are kept is not tracked here.

## Where the data the project uses lives

The new project folder is `My Drive/Colab Projects/Twitter Protests/`, with `BLM/` and `WLF/` inside. The three legacy Drive folders are archives: nothing in this repo writes to them. By name: "Iran Twitter" (the WLF project, with a partial copy of the BLM code in its `BLM/` subfolder), "BLM Twitter Code Repository" (the full BLM project; `Code/v2/` is its cleaned, numbered pipeline) and "BLM Twitter" (BLM paper material). They are shared with named people only; ask the owner for access. The legacy code and notes, without data, are read from a local copy in `_local/legacy/` (gitignored), mirroring those folders; a collaborator gets it from the owner or downloads the code folders from Drive into it.

**A Drive folder is identified by its name and path, never by a link or an id.** Links and ids are not written into any tracked file.

One row per selected file, selected on 2026-12-05; registry keys match `src/<pipeline>/paths.py` and each pipeline document's copy list. Sizes are not recorded in the saved Drive listings. None of these files is on the new Drive folder yet.

| Dataset | Pipeline | Legacy notebook that produced it | Legacy location (folder path) | Registry key in the new folder | Approx. size | Ids anonymized? |
|:---|:---|:---|:---|:---|:---|:---|
| network_data.csv | BLM | Code/BLM Preprocessor - MAIN IGNACIO ALL + BIOS | "BLM Twitter Code Repository" / `CoreData/network_data.csv` | `network_data` | not recorded | no |
| content_data | BLM | Code/BLM Preprocessor - MAIN | "BLM Twitter Code Repository" / `CoreData/content_data` | `content_data` | not recorded | no |
| content_data_full | BLM | producer not found in the legacy code | "BLM Twitter Code Repository" / `CoreData/content_data_full` | `content_data_full` | not recorded | no |
| content_data_full_v2 | BLM | Code/BLM Preprocessor - MAIN IGNACIO ALL + BIOS | "BLM Twitter Code Repository" / `CoreData/content_data_full_v2` | `content_data_full_v2` | not recorded | no |
| users_data | BLM | Code/BLM Preprocessor - MAIN | "BLM Twitter Code Repository" / `CoreData/users_data` | `users_data` | not recorded | no |
| rt_geolocation_data | BLM | Code/BLM Preprocessor - MAIN | "BLM Twitter Code Repository" / `CoreData/rt_geolocation_data` | `rt_geolocation_data` | not recorded | no |
| tweet_retweet.pickle | BLM | Code/Bios Preprocessing | "BLM Twitter Code Repository" / `CoreData/tweet_retweet.pickle` | `tweet_retweet` | not recorded | no |
| tweet_retweet_v2.pickle | BLM | Code/Bios Preprocessing | "BLM Twitter Code Repository" / `CoreData/tweet_retweet_v2.pickle` | `tweet_retweet_v2` | not recorded | no |
| tweet_data_points.pickle | BLM | Code/Bios Preprocessing | "BLM Twitter Code Repository" / `CoreData/tweet_data_points.pickle` | `tweet_data_points` | not recorded | no |
| author_stats_dict.pickle | BLM | Code/Bios Preprocessing | "BLM Twitter Code Repository" / `CoreData/author_stats_dict.pickle` | `author_stats_dict` | not recorded | no |
| clustering_all.csv | BLM | NetworksCommunities/network creation and clustering v2 | "BLM Twitter Code Repository" / `NetworksCommunities/clustering_all.csv` | `clustering_all` | not recorded | no |
| clustering_valid_clusters.csv | BLM | NetworksCommunities/network creation and clustering v2 | "BLM Twitter Code Repository" / `NetworksCommunities/clustering_valid_clusters.csv` | `clustering_valid_clusters` | not recorded | no |
| clustering_valid_subclusters.csv | BLM | NetworksCommunities/network creation and clustering v2 | "BLM Twitter Code Repository" / `NetworksCommunities/clustering_valid_subclusters.csv` | `clustering_valid_subclusters` | not recorded | no |
| USA_2020_2021_Feb12.csv | BLM | producer not found in the legacy code (external dataset) | "BLM Twitter Code Repository" / `NetworksCommunities/USA_2020_2021_Feb12.csv` | `usa_protest_events` | not recorded | no people |
| pre_basic_counts_dict.pkl | WLF | producer not found in the legacy code | "Iran Twitter" / `Data Sets/Pre Data Sets/pre_basic_counts_dict.pkl` | `pre_basic_counts_dict` | not recorded | not established |
| pre_genericity_predicted_twits_dict.json | WLF | producer not found in the legacy code | "Iran Twitter" / `Data Sets/Pre Data Sets/pre_genericity_predicted_twits_dict.json` | `pre_genericity_predicted_twits_dict` | not recorded | not established |
| Pre_Network.gml | WLF | producer not found in the legacy code | "Iran Twitter" / `Data Sets/Pre Data Sets/Pre_Network.gml` | `pre_network_gml` | not recorded | not established |
| Pre_Network.json | WLF | producer not found in the legacy code | "Iran Twitter" / `Data Sets/Pre Data Sets/Pre_Network.json` | `pre_network_json` | not recorded | not established |
| pre_network_dict.pkl | WLF | producer not found in the legacy code | "Iran Twitter" / `Data Sets/Pre Data Sets/pre_network_dict.pkl` | `pre_network_dict` | not recorded | not established |
| pre_preprocessed_sample.json | WLF | Code/Backup Code/1. Process Pre Data Sets | "Iran Twitter" / `Data Sets/Pre Data Sets/pre_preprocessed_sample.json` | `pre_preprocessed_sample` | not recorded | no (v1, anonymizer off) |
| pre_preprocessed_sample_v2.json | WLF | Code/Re Backup Code/1. Process Pre Data Sets v2 | "Iran Twitter" / `Data Sets/Pre Data Sets/pre_preprocessed_sample_v2.json` | `pre_preprocessed_sample_v2` | not recorded | no (Pre v2) |
| pre_timeline_dict.pkl | WLF | producer not found in the legacy code | "Iran Twitter" / `Data Sets/Pre Data Sets/pre_timeline_dict.pkl` | `pre_timeline_dict` | not recorded | not established |
| pre_withretweets_twits_dict.json | WLF | Code/Backup Code/1. Process Pre Data Sets | "Iran Twitter" / `Data Sets/Pre Data Sets/pre_withretweets_twits_dict.json` | `pre_withretweets_twits_dict` | not recorded | no (v1, anonymizer off) |
| pre_withretweets_twits_dict_v2.json | WLF | Code/Re Backup Code/1. Process Pre Data Sets v2 | "Iran Twitter" / `Data Sets/Pre Data Sets/pre_withretweets_twits_dict_v2.json` | `pre_withretweets_twits_dict_v2` | not recorded | no (Pre v2) |
| post_authors_profile_dict.pkl | WLF | Code/Re Backup Code/2. Post Specific Data Sets | "Iran Twitter" / `Data Sets/Post Data Sets/post_authors_profile_dict.pkl` | `post_authors_profile_dict` | not recorded | no (decrypted) |
| post_basic_counts_dict.pkl | WLF | Code/Re Backup Code/2. Post Specific Data Sets | "Iran Twitter" / `Data Sets/Post Data Sets/post_basic_counts_dict.pkl` | `post_basic_counts_dict` | not recorded | no (decrypted) |
| post_network_dict.pkl | WLF | Code/Re Backup Code/2. Post Specific Data Sets | "Iran Twitter" / `Data Sets/Post Data Sets/post_network_dict.pkl` | `post_network_dict` | not recorded | no (decrypted) |
| post_preprocessed_sample.json | WLF | Code/Backup Code/1. Process Post Data Set | "Iran Twitter" / `Data Sets/Post Data Sets/post_preprocessed_sample.json` | `post_preprocessed_sample` | not recorded | no (v1, anonymizer off) |
| post_preprocessed_sample_1.json | WLF | producer not found in the legacy code | "Iran Twitter" / `Data Sets/Post Data Sets/post_preprocessed_sample_1.json` | `post_preprocessed_sample_1` | not recorded | no, if split from the v1 sample |
| post_preprocessed_sample_2.json | WLF | producer not found in the legacy code | "Iran Twitter" / `Data Sets/Post Data Sets/post_preprocessed_sample_2.json` | `post_preprocessed_sample_2` | not recorded | no, if split from the v1 sample |
| post_preprocessed_sample_3.json | WLF | producer not found in the legacy code | "Iran Twitter" / `Data Sets/Post Data Sets/post_preprocessed_sample_3.json` | `post_preprocessed_sample_3` | not recorded | no, if split from the v1 sample |
| post_preprocessed_sample_v2.json | WLF | Code/Backup Code/Copy of 1. Process Post Data Set v2 or a v3 notebook | "Iran Twitter" / `Data Sets/Post Data Sets/post_preprocessed_sample_v2.json` | `post_preprocessed_sample_v2` | not recorded | no (tweet ids raw), or encrypted and reversible |
| post_processed_file_list | WLF | the Post processing notebooks | "Iran Twitter" / `Data Sets/Post Data Sets/post_processed_file_list` | `post_processed_file_list` | not recorded | no people |
| post_randomtenpercent_twits_dict.json | WLF | Code/Backup Code/1. Process Post Data Set | "Iran Twitter" / `Data Sets/Post Data Sets/post_randomtenpercent_twits_dict.json` | `post_randomtenpercent_twits_dict` | not recorded | no (v1, anonymizer off) |
| post_randomtenpercent_twits_dict_v2.json | WLF | Code/Backup Code/Copy of 1. Process Post Data Set v2 or a v3 notebook | "Iran Twitter" / `Data Sets/Post Data Sets/post_randomtenpercent_twits_dict_v2.json` | `post_randomtenpercent_twits_dict_v2` | not recorded | no (tweet ids raw), or encrypted and reversible |
| post_timeline_dict.pkl | WLF | Code/Re Backup Code/2. Post Specific Data Sets | "Iran Twitter" / `Data Sets/Post Data Sets/post_timeline_dict.pkl` | `post_timeline_dict` | not recorded | no (decrypted) |
| post_toptenpercent_twits_dict.json | WLF | Code/Backup Code/1. Process Post Data Set | "Iran Twitter" / `Data Sets/Post Data Sets/post_toptenpercent_twits_dict.json` | `post_toptenpercent_twits_dict` | not recorded | no (v1, anonymizer off) |
| post_toptenpercent_twits_dict_v2.json | WLF | Code/Backup Code/Copy of 1. Process Post Data Set v2 or a v3 notebook | "Iran Twitter" / `Data Sets/Post Data Sets/post_toptenpercent_twits_dict_v2.json` | `post_toptenpercent_twits_dict_v2` | not recorded | no (tweet ids raw), or encrypted and reversible |
| post_withlikes_twits_dict_v2.json | WLF | Code/Latest Code Backup/1. Process Post Data Set v3 (encryption + mapping) | "Iran Twitter" / `Data Sets/Post Data Sets/post_withlikes_twits_dict_v2.json` | `post_withlikes_twits_dict_v2` | not recorded | encrypted, reversible (v3) |
| post_withretweets_twits_dict.json | WLF | Code/Backup Code/1. Process Post Data Set | "Iran Twitter" / `Data Sets/Post Data Sets/post_withretweets_twits_dict.json` | `post_withretweets_twits_dict` | not recorded | no (v1, anonymizer off) |
| post_withretweets_twits_dict_v2.json | WLF | Code/Backup Code/Copy of 1. Process Post Data Set v2 or Code/Latest Code Backup/1. Process MAC Data Set | "Iran Twitter" / `Data Sets/Post Data Sets/post_withretweets_twits_dict_v2.json` | `post_withretweets_twits_dict_v2` | not recorded | no (tweet ids raw), or encrypted and reversible |
| author_dictionary.json | WLF | producer not found in the legacy code | "Iran Twitter" / `Data Sets/Predictions/author_dictionary.json` | `predictions_author_dictionary_json` | not recorded | not established |
| author_dictionary.pkl | WLF | Code/A. Author Post-Classification Profiling | "Iran Twitter" / `Data Sets/Predictions/author_dictionary.pkl` | `predictions_author_dictionary_pkl` | not recorded | no |
| big_corpus.pkl | WLF | Code/Backup Code/Copy of A. Topic Modeling | "Iran Twitter" / `Data Sets/Predictions/big_corpus.pkl` | `predictions_big_corpus` | not recorded | no |
| FULL_dict.json | WLF | Code/Latest Code Backup/A. Merging Dictionaries | "Iran Twitter" / `Data Sets/Predictions/FULL_dict.json` | `predictions_full_dict_json` | not recorded | no |
| FULL_dict.pkl | WLF | Code/Latest Code Backup/A. Merging Dictionaries | "Iran Twitter" / `Data Sets/Predictions/FULL_dict.pkl` | `predictions_full_dict_pkl` | not recorded | no |
| FULL_genericity_dict.pkl | WLF | Code/Latest Code Backup/A. Merging Dictionaries | "Iran Twitter" / `Data Sets/Predictions/FULL_genericity_dict.pkl` | `predictions_full_genericity_dict` | not recorded | no |
| FULL_genericity_predicted_twits_dict.json | WLF | Code/Latest Code Backup/A. Merging Dictionaries | "Iran Twitter" / `Data Sets/Predictions/FULL_genericity_predicted_twits_dict.json` | `predictions_full_genericity_predicted_twits_dict` | not recorded | no |
| genericity_predicted_twits_dict.json | WLF | Code/A. Genericity Classification Prediction | "Iran Twitter" / `Data Sets/Predictions/genericity_predicted_twits_dict.json` | `predictions_genericity_predicted_twits_dict` | not recorded | no (v1 source) |
| labeled_author_dictionary.pkl | WLF | Code/A. Author Post-Classification Profiling | "Iran Twitter" / `Data Sets/Predictions/labeled_author_dictionary.pkl` | `predictions_labeled_author_dictionary` | not recorded | no |
| political_predicted_twits_dict_v2.pkl | WLF | Code/A. Political Classification Prediction | "Iran Twitter" / `Data Sets/Predictions/political_predicted_twits_dict_v2.pkl` | `predictions_political_predicted_twits_dict_v2` | not recorded | no (v1 source) |
| political_predicted_twits_dict_v3.json | WLF | Code/A. Political Classification Prediction | "Iran Twitter" / `Data Sets/Predictions/political_predicted_twits_dict_v3.json` | `predictions_political_predicted_twits_dict_v3_json` | not recorded | no (v1 source) |
| political_predicted_twits_dict_v3.pkl | WLF | Code/A. Political Classification Prediction | "Iran Twitter" / `Data Sets/Predictions/political_predicted_twits_dict_v3.pkl` | `predictions_political_predicted_twits_dict_v3_pkl` | not recorded | no (v1 source) |
| post_FULL_dict.json | WLF | Code/Latest Code Backup/A. Merging Dictionaries | "Iran Twitter" / `Data Sets/Predictions/post_FULL_dict.json` | `predictions_post_full_dict_json` | not recorded | no |
| post_FULL_dict.pkl | WLF | Code/Latest Code Backup/A. Merging Dictionaries | "Iran Twitter" / `Data Sets/Predictions/post_FULL_dict.pkl` | `predictions_post_full_dict_pkl` | not recorded | no |
| post_genericity_dict.json | WLF | producer not found in the legacy code | "Iran Twitter" / `Data Sets/Predictions/post_genericity_dict.json` | `predictions_post_genericity_dict` | not recorded | not established |
| post_genericity_predicted_twits_dict.json | WLF | Code/Neural_Corpus_Labeling | "Iran Twitter" / `Data Sets/Predictions/post_genericity_predicted_twits_dict.json` | `predictions_post_genericity_predicted_twits_dict_json` | not recorded | no (v1 source) |
| post_genericity_predicted_twits_dict.pkl | WLF | Code/Latest Code Backup/A. Merging Dictionaries | "Iran Twitter" / `Data Sets/Predictions/post_genericity_predicted_twits_dict.pkl` | `predictions_post_genericity_predicted_twits_dict_pkl` | not recorded | no |
| post_genericity_predicted_twits_dict_1.json | WLF | Code/A. Neural_Corpus_Labeling_1, _2, _3 | "Iran Twitter" / `Data Sets/Predictions/post_genericity_predicted_twits_dict_1.json` | `predictions_post_genericity_predicted_twits_dict_1` | not recorded | no, if split from the v1 sample |
| post_genericity_predicted_twits_dict_2.json | WLF | Code/A. Neural_Corpus_Labeling_1, _2, _3 | "Iran Twitter" / `Data Sets/Predictions/post_genericity_predicted_twits_dict_2.json` | `predictions_post_genericity_predicted_twits_dict_2` | not recorded | no, if split from the v1 sample |
| post_genericity_predicted_twits_dict_3.json | WLF | Code/A. Neural_Corpus_Labeling_1, _2, _3 | "Iran Twitter" / `Data Sets/Predictions/post_genericity_predicted_twits_dict_3.json` | `predictions_post_genericity_predicted_twits_dict_3` | not recorded | no, if split from the v1 sample |
| pre_genericity_predicted_twits_dict.json | WLF | producer not found in the legacy code | "Iran Twitter" / `Data Sets/Predictions/pre_genericity_predicted_twits_dict.json` | `predictions_pre_genericity_predicted_twits_dict` | not recorded | not established |
| sentences_corpus.pkl | WLF | Code/A. Topic Modeling | "Iran Twitter" / `Data Sets/Predictions/sentences_corpus.pkl` | `predictions_sentences_corpus` | not recorded | no |
| sorted_twit_list.pkl | WLF | Code/Backup Code/Copy of A. Topic Modeling | "Iran Twitter" / `Data Sets/Predictions/sorted_twit_list.pkl` | `predictions_sorted_twit_list` | not recorded | no |
| aggregated_annotations | WLF | producer not found in the legacy code (hand labels) | "Iran Twitter" / `Data Sets/Annotated Data/aggregated_annotations` | `annotated_aggregated_annotations_noext` | not recorded | not established |
| aggregated_annotations.csv | WLF | producer not found in the legacy code (hand labels) | "Iran Twitter" / `Data Sets/Annotated Data/aggregated_annotations.csv` | `annotated_aggregated_annotations_csv` | not recorded | not established |
| hashtag_examples_labeled.xlsx | WLF | producer not found in the legacy code (hand labels) | "Iran Twitter" / `Data Sets/Annotated Data/hashtag_examples_labeled.xlsx` | `annotated_hashtag_examples_labeled` | not recorded | not established |
| Political_Attitude_Labeled.xlsx | WLF | producer not found in the legacy code (hand labels) | "Iran Twitter" / `Data Sets/Annotated Data/Political_Attitude_Labeled.xlsx` | `annotated_political_attitude_labeled` | not recorded | not established |
| stopwords.txt | WLF | not traced | "Iran Twitter" / `Data Sets/Annotated Data/stopwords.txt` | `annotated_stopwords` | not recorded | no people |

## What never enters git

- Tweet text, tweet ids, user ids, handles, names, and anything that can retrieve a tweet or identify its author.
- Any third-party dataset, in whole or in part.
- The anonymization key and dictionary.
- Notebook outputs (stripped on commit; see [PUBLICATION_CHECKLIST.md](../PUBLICATION_CHECKLIST.md)).

**Only aggregates leave Drive.** A run on Colab returns an aggregate run report: counts, metrics, parameters and registry keys, with no long strings and no digit run of 15 or more. Figures and export tables in `results/` are aggregates too.

## The anonymization key and dictionary

They stay in the legacy Drive folder where they are now. They are **not** copied to the new project folder and never enter git. No pipeline stage may read them.

## Drive sharing

The new project folder is shared with **named people only**, never by "anyone with the link".

## Terms and open questions

The terms of access to both datasets, and the authors' open questions about them, are kept in a private document: `DATA_AGREEMENT.md` in the project's Drive folder, `Twitter Protests/governance/`, shared with named people only. It is not in git because it summarises agreements with third parties. This repository cites its questions by number. Until an author records an answer there:

- **WLF files may be stored in the project folder** (question 6, answered 2026-12-06). Question 13 is still open.
- **Whether the selected BLM files may be stored on Drive** is question 11.
- **Only aggregates leave Drive** in either pipeline (above).
