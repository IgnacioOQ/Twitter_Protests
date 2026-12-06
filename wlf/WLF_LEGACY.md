# WLF legacy inventory

What the legacy Women, Life, Freedom material is, which of it the project uses, and where each used file came from. Written 2026-12-05 by reading the code cells of the local mirror (outputs were not read) and the saved listing of the Drive folder.

**Source.** Drive folder "Iran Twitter", whose legacy notebooks address it as `My Drive/Colab Projects/Iran Twitter/`. The code and documents are mirrored, untracked, in `_local/legacy/wlf/iran_twitter/`; the folder listing is in `_local/legacy/drive_listings/`. Paths below are relative to "Iran Twitter". Its `BLM/` subfolder belongs to the BLM inventory. Data folders were not downloaded and are known only from the listing; no file contents were inspected.

## The selection

**Decided by Ignacio on 2026-12-05:** the project uses `Data Sets/Pre Data Sets/`, `Data Sets/Post Data Sets/` (without `post_anonymization_dictionary.json`), `Data Sets/Predictions/` and `Data Sets/Annotated Data/`. These hold the before and after windows of the study presented in February 2024, its classifier predictions and its hand labels.

**Approval of non-anonymized files.** As the code shows (next section), none of the selected files can be treated as anonymized. **Ignacio approved keeping the selection on 2026-12-05.** The approval covers this inventory only. Copying them to the new Drive folder waited for governance question 6, answered on 2026-12-06 ([wlf/WLF_PIPELINE.md](WLF_PIPELINE.md), Decisions).

**The selection is not the "main sequence".** The document `Code Explanation` names `1. Extracting Hashtags MAC`, `2. MAC Specific Data Sets` and `3. MAC Descriptive Statistics` as the main sequence. Those work on `Data Sets/Preprocessing_Full_MAC_Sample/` and write to `Data Sets/MAC Data Sets/`, neither of which is selected.

## How the selected files were anonymized, according to the code

Four regimes, depending on which notebook wrote a file:

| Regime | Notebooks | Tweet ids | Author ids, names | Tweet text | Reversible? |
|:---|:---|:---|:---|:---|:---|
| **v1, anonymizer off** | `Code/Backup Code/1. Process Pre Data Sets`, `A1. Processi Pre Data Sets`, `1. Process Post Data Set` | raw | raw: `anonymizer()` is defined, but `process_tweet(..., anon=False)` is the default and every call leaves it off | raw | not anonymized |
| **Pre v2, no anonymizer** | `Code/Re Backup Code/1. Process Pre Data Sets v2` | raw | raw | raw | not anonymized |
| **Post v2, random authors** | `Code/Backup Code/Copy of 1. Process Post Data Set v2` (`anon=True`) | raw | random number and random name per author, mapping saved in `post_anonymization_dictionary.json` | raw | yes, with that dictionary |
| **v3, encryption** | `Code/Latest Code Backup/1. Process Post Data Set v3 (encryption + mapping)`, `1. Process MAC Data Set`, and the three `v3` notebooks in `Code/Re Backup Code/` | encrypted | encrypted ids and screen names | encrypted | **yes**: Fernet or AES-GCM reversible; `Code/Re Backup Code/2. Post Specific Data Sets` decrypts them |

Files derived from these, such as the predictions and the post dicts, inherit their source's regime. Several file names were written by more than one regime; which notebook wrote the copy on Drive cannot be told from the code. Where that matters it is said below.

## The selected data

"Ids" says whether the file's tweet and author ids are anonymized, per the table above.

### `Data Sets/Pre Data Sets/` (before window)

| File | What it is | Written by | From | Ids | Identifies people |
|:---|:---|:---|:---|:---|:---|
| `pre_preprocessed_sample.json` | Processed before-window tweets, one record per line: tweet id, date, counts, text, hashtags, author screen name, name, id, followers, friends | `Code/Backup Code/1. Process Pre Data Sets` (also `A1. Processi Pre Data Sets`) | raw MAC `.ndjson.zst` parts | not anonymized (v1) | tweet ids, author ids, screen names, names, text |
| `pre_withretweets_twits_dict.json` | The same tweets keyed by id, with their retweets | same | same | not anonymized (v1) | same |
| `pre_preprocessed_sample_v2.json`, `pre_withretweets_twits_dict_v2.json` | Second processing of the same window | `Code/Re Backup Code/1. Process Pre Data Sets v2` | same | not anonymized (Pre v2) | same |
| `pre_basic_counts_dict.pkl`, `pre_timeline_dict.pkl`, `pre_network_dict.pkl` | Counts, timeline and network dictionaries for the before window, by their names and by the post-window equivalents | producer not found in the legacy code (the code writes these names only without the `pre_` prefix) | | not established | network dicts key on author ids in the post-window equivalents |
| `Pre_Network.gml`, `Pre_Network.json` | Before-window network | producer not found in the legacy code; `Code/Latest Code Backup/A. Networks` reads the JSON | | not established | node ids |
| `pre_genericity_predicted_twits_dict.json` | Genericity predictions for the before window | producer not found in the legacy code | | not established | keyed by tweet id |
| `Network.png`, `Network v2.png`, `modularity.gephi` | Network images and a Gephi project | not traced (not data) | | | |

### `Data Sets/Post Data Sets/` (after window)

| File | What it is | Written by | From | Ids | Identifies people |
|:---|:---|:---|:---|:---|:---|
| `post_preprocessed_sample.json`, `post_withretweets_twits_dict.json`, `post_randomtenpercent_twits_dict.json`, `post_toptenpercent_twits_dict.json` | Processed after-window tweets: all, keyed with retweets, a random 10% and the top 10% by attention | `Code/Backup Code/1. Process Post Data Set` | raw MAC files | not anonymized (v1) | tweet ids, author ids, screen names, names, text |
| `post_preprocessed_sample_v2.json`, `post_randomtenpercent_twits_dict_v2.json`, `post_toptenpercent_twits_dict_v2.json` | Second processing | written by `Copy of 1. Process Post Data Set v2` **or** a v3 notebook; the Drive copy's writer cannot be told from the code | raw MAC files | Post v2: raw tweet ids and text; v3: encrypted, reversible | tweet ids and text in either case |
| `post_withretweets_twits_dict_v2.json` | Keyed with retweets, second processing | `Copy of 1. Process Post Data Set v2` or `Code/Latest Code Backup/1. Process MAC Data Set` | raw MAC files | as above | as above |
| `post_withlikes_twits_dict_v2.json` | Keyed with likes, third processing | a v3 notebook; reference `Code/Latest Code Backup/1. Process Post Data Set v3 (encryption + mapping)` | raw MAC files | encrypted, reversible (v3) | as above once decrypted |
| `post_preprocessed_sample_1.json`, `_2.json`, `_3.json` | The after-window sample in three parts, read by the three split labelling notebooks | producer not found in the legacy code | `post_preprocessed_sample.json`, by their readers | not anonymized, if split from v1 | as v1 |
| `post_authors_profile_dict.pkl`, `post_basic_counts_dict.pkl`, `post_timeline_dict.pkl`, `post_network_dict.pkl` | Author profiles, counts, timeline and author network for the after window | `Code/Re Backup Code/2. Post Specific Data Sets` | `post_withlikes_twits_dict_v2.json`, **decrypted** | not anonymized (decrypted) | author ids, screen names, profile fields |
| `post_processed_file_list` | Names of the raw MAC files already processed | the Post processors (all regimes) | | no people | none |
| ~~`post_anonymization_dictionary.json`~~ | Maps anonymized ids back to real ids, names and screen names | | | | **excluded from the selection**, never copied, never read |

### `Data Sets/Predictions/`

| File | What it is | Written by | From | Ids | Identifies people |
|:---|:---|:---|:---|:---|:---|
| `political_predicted_twits_dict_v2.pkl`, `political_predicted_twits_dict_v3.json`, `political_predicted_twits_dict_v3.pkl` | Political attitude prediction per tweet (pro-protest, pro-government, other) with tweet id and text | `Code/A. Political Classification Prediction` (`v2.pkl` also by its backup copy) | `pre_preprocessed_sample.json`, `post_preprocessed_sample.json`, `pol_logreg_model.pickle` | not anonymized (v1 source) | tweet ids, text |
| `genericity_predicted_twits_dict.json` | Genericity prediction per tweet, logistic-regression model | `Code/A. Genericity Classification Prediction` | the pre and post samples, `gen_logreg_model.pickle` | not anonymized (v1 source) | tweet ids, text |
| `post_genericity_predicted_twits_dict_1.json`, `_2.json`, `_3.json` | Genericity per tweet from the fine-tuned Persian BERT, one file per sample part | `Code/A. Neural_Corpus_Labeling_1`, `_2`, `_3` | `post_preprocessed_sample_1`, `_2`, `_3` | not anonymized, if split from v1 | tweet ids, text |
| `post_genericity_predicted_twits_dict.json` | The same for the whole sample | `Code/Neural_Corpus_Labeling` (also merged by `A. Merging Dictionaries`) | `post_preprocessed_sample.json` | not anonymized (v1 source) | tweet ids, text |
| `post_genericity_predicted_twits_dict.pkl`, `FULL_genericity_predicted_twits_dict.json`, `FULL_genericity_dict.pkl`, `FULL_dict.json`, `FULL_dict.pkl`, `post_FULL_dict.json`, `post_FULL_dict.pkl` | Merged per-tweet dictionaries: attitude and genericity together, for both windows (`FULL`) and the after window (`post_FULL`) | `Code/Latest Code Backup/A. Merging Dictionaries` | the three neural parts, `genericity_predicted_twits_dict.json`, `pre_genericity_predicted_twits_dict.json`, the political predictions | not anonymized | tweet ids, text |
| `pre_genericity_predicted_twits_dict.json`, `post_genericity_dict.json` | Genericity per tweet, before window; an after-window genericity dict | producer not found in the legacy code | | not established | keyed by tweet id |
| `author_dictionary.pkl`, `labeled_author_dictionary.pkl` | Per author: tweets and predicted attitudes; the labelled version adds an attitude label per author | `Code/A. Author Post-Classification Profiling` | `political_predicted_twits_dict_v3.json`, `Data Sets/Networks/network_dict.pkl` | not anonymized | author ids |
| `author_dictionary.json` | JSON version of the author dictionary | producer not found in the legacy code; read by a backup topic-modelling notebook | | not established | author ids |
| `big_corpus.pkl`, `sorted_twit_list.pkl` | Topic-modelling corpus and tweets sorted by attention | `Code/Backup Code/Copy of A. Topic Modeling` | the author dictionary, `FULL_dict.json` | not anonymized | tweet text |
| `sentences_corpus.pkl` | Sentence-split corpus | `Code/A. Topic Modeling` (also its backup copy) | `author_dictionary.pkl`, `big_corpus.pkl` | | tweet text |

### `Data Sets/Annotated Data/`

| File | What it is | Written by | From | Ids | Identifies people |
|:---|:---|:---|:---|:---|:---|
| `aggregated_annotations.csv`, `aggregated_annotations` | The aggregated hand labels (about 1,500 tweets: attitude per tweet, genericity per sentence) | producer not found in the legacy code (labelled by people outside the code) | examples gathered by `A. Pre Gathering Examples fro Classification` and `A. Post Gathering Examples for Labeling` | not established | tweet text |
| `Political_Attitude_Labeled.xlsx` | Attitude labels | producer not found in the legacy code (hand labelling) | same | not established | tweet text |
| `hashtag_examples_labeled.xlsx` | Hashtags labelled by stance | producer not found in the legacy code (hand labelling) | `hashtag_examples_short.csv`, by name | | hashtags |
| `stopwords.txt` | Persian stopword list | not traced | | no people | none |

## The notebooks that matter

Every legacy file that writes a selected file or reads one. "Reference" names the version a port should follow, chosen by comparing code cells.

### Producers

| Notebook | What it does | Reads | Writes (selected) | Status |
|:---|:---|:---|:---|:---|
| `Code/Backup Code/1. Process Pre Data Sets.ipynb` | Decompresses the before-window MAC parts and builds the processed sample, the retweet-keyed dict and the 10% samples | raw `.ndjson.zst` parts | `pre_preprocessed_sample.json`, `pre_withretweets_twits_dict.json` | **reference** for these two (v1, anonymizer off) |
| `Code/Backup Code/A1. Processi Pre Data Sets.ipynb` | Variant that also writes a simplified dict | same | same | superseded by the above (134 differing lines) |
| `Code/Re Backup Code/1. Process Pre Data Sets v2.ipynb` | Second processing without the anonymizer | same | `pre_preprocessed_sample_v2.json`, `pre_withretweets_twits_dict_v2.json` | **reference** for the `_v2` files |
| `Code/Backup Code/1. Process Post Data Set.ipynb` | Same as the Pre notebook for the after window | raw MAC `.tar` files | the four unsuffixed post files, `post_processed_file_list` | **reference** for the unsuffixed post files |
| `Code/Backup Code/Copy of 1. Process Post Data Set v2.ipynb` | Second processing with random author ids and names | same | the `_v2` random, top, preprocessed and with-retweets files | candidate writer of the `_v2` files (144 differing lines from v1) |
| `Code/Latest Code Backup/1. Process Post Data Set v3 (encryption + mapping).ipynb` | Third processing: Fernet encryption of ids, screen names and text, with an id mapping | same | the `_v2` files, `post_withlikes_twits_dict_v2.json` | **reference** for `post_withlikes_twits_dict_v2.json` |
| `Code/Re Backup Code/1. Process Post Data Set v3 (encryption).ipynb` | Earlier v3 without the mapping | same | same | superseded (52 differing lines) |
| `Code/Re Backup Code/1. Process Post Data Set v3 (new encryption).ipynb` | v3 with AES-GCM | same | same | alternative; not the reference |
| `Code/Re Backup Code/1. Process Post Data Set v3 (new encryption, multiprocessing).ipynb` | The same, parallelised | same | same | alternative (197 differing lines) |
| `Code/Latest Code Backup/1. Process MAC Data Set.ipynb` | v3 encryption applied to the whole MAC archive by month and day | raw monthly MAC files | daily processed files, and the post `_v2` names | candidate writer of `post_withretweets_twits_dict_v2.json`; its main output is outside the selection |
| `Code/Re Backup Code/2. Post Specific Data Sets.ipynb` | Decrypts the v3 data and builds profile, count, timeline and network dicts | `post_withlikes_twits_dict_v2.json` | the four `post_*_dict.pkl` | **reference** |
| `Code/A. Political Classification Prediction.ipynb` | Applies the attitude classifier to both samples | pre and post samples, `pol_logreg_model.pickle`, `stopwords.txt` | the three `political_predicted_*` files | **reference** |
| `Code/Backup Code/Copy of A. Political Classification Prediction.ipynb` | earlier copy | same | `political_predicted_twits_dict_v2.*` | superseded (8 differing lines) |
| `Code/A. Genericity Classification Prediction.ipynb` | Applies the logistic-regression genericity classifier | pre and post samples, `gen_logreg_model.pickle`, `stopwords.txt` | `genericity_predicted_twits_dict.json` | **reference** |
| `Code/Neural_Corpus_Labeling.ipynb` | Applies the fine-tuned Persian BERT genericity model | `post_preprocessed_sample.json` | `post_genericity_predicted_twits_dict.json` | **reference** for the whole-sample file |
| `Code/Backup Code/Copy of Neural_Corpus_Labeling.ipynb` | identical code | | | superseded (identical) |
| `Code/A. Neural_Corpus_Labeling_1.ipynb`, `_2.ipynb`, `_3.ipynb` | The same on one sample part each | `post_preprocessed_sample_1/2/3.json` | `post_genericity_predicted_twits_dict_1/2/3.json` | **reference** each for its part (7 lines differ from the whole-sample version) |
| `Code/Latest Code Backup/A. Merging Dictionaries.ipynb` | Merges the genericity parts and the attitude predictions | the neural parts, the genericity and political predictions | the `FULL_*`, `post_FULL_*` and merged genericity files | **reference** |
| `Code/A. Author Post-Classification Profiling.ipynb` | Aggregates predictions per author, labels authors, builds the labelled network | `political_predicted_twits_dict_v3.json`, `network_dict.pkl` | `author_dictionary.pkl`, `labeled_author_dictionary.pkl` | **reference** |
| `Code/Latest Code Backup/Copy of A. Author Post-Classification Profiling.ipynb` | identical code | | | superseded (identical) |
| `Code/A. Topic Modeling.ipynb` | LDA topic models on the author corpus | `author_dictionary.pkl`, `big_corpus.pkl`, `stopwords.txt` | `sentences_corpus.pkl` | **reference** for topic modelling |
| `Code/Backup Code/Copy of A. Topic Modeling.ipynb` | Earlier version that also builds the corpus | `author_dictionary.pkl`, `author_dictionary.json`, `FULL_dict.json` | `big_corpus.pkl`, `sorted_twit_list.pkl`, `sentences_corpus.pkl` | reference for `big_corpus.pkl` and `sorted_twit_list.pkl` (212 differing lines) |
| `Code/Backup Code/Copy of A. Topic Modeling(1).ipynb` | Earliest version | political predictions (unversioned), `stopwords.txt` | text corpora (not selected) | superseded |

### Readers

| Notebook | What it does | Reads (selected) | Status |
|:---|:---|:---|:---|
| `Code/A. Political Classification Training.ipynb` | Trains the attitude classifier (logistic regression on bag of words) | `Political_Attitude_Labeled.xlsx`, `aggregated_annotations.csv`, `stopwords.txt` | **reference** |
| `For Clustering/A. Political Classification.ipynb` | Earlier version of the same | same | superseded (81 differing lines) |
| `Code/A. Genericity Classification Training.ipynb` | Trains the genericity classifiers | same | **reference** |
| `For Clustering/A. Genericity Classification.ipynb` | Earlier version | same | superseded (177 differing lines) |
| `Code/babaks_training_code.py` | Fine-tunes the Persian BERT genericity model | `aggregated_annotations.csv` | **reference** for the neural model |
| `For Clustering/A. Hashtags for Political Classification.ipynb` | Stance from labelled hashtags | `hashtag_examples_labeled.xlsx`, `stopwords.txt` | reference |
| `For Clustering/Clustering Analysis.ipynb` | identical code | | superseded (identical) |
| `Code/A. Pre Gathering Examples fro Classification.ipynb` | Draws before-window examples for labelling | `pre_preprocessed_sample.json` | reference |
| `Code/A. Post Gathering Examples for Labeling.ipynb` | Draws after-window examples for labelling | `post_preprocessed_sample.json`, `post_randomtenpercent_twits_dict.json` | reference |
| `Code/A. Top Author Selection.ipynb` | Ranks after-window authors | `post_authors_profile_dict.pkl`, `post_preprocessed_sample.json` | reference |
| `Code/Latest Code Backup/Copy of A. Top Author Selection.ipynb` | identical code | | superseded (identical) |
| `Code/A. Classification Plotting and Some Stats.ipynb` | The presented figures and tests: attitude and genericity before and after | `political_predicted_twits_dict_v2.pkl`, `FULL_dict.json` | **reference** for the presented results |
| `Code/Latest Code Backup/Copy of A. Classification Plotting and Some Stats.ipynb` | identical code | | superseded (identical) |
| `Code/Latest Code Backup/A. Networks.ipynb` | Count, timeline and network dicts and a network from the `_v2` samples (written to `Data Sets/Networks/`) | `pre_preprocessed_sample_v2.json`, `post_preprocessed_sample_v2.json`, `Pre_Network.json` | reference |
| `Code/Re Backup Code/3. Post Descriptive Statistics.ipynb` | After-window descriptive statistics and network | the four `post_*_dict.pkl` | reference |
| `Code/Re Backup Code/Getting Samples.ipynb` | Draws examples to label from the merged predictions | `post_FULL_dict.pkl` | reference |
| `Code/Re Backup Code/3. tbip.ipynb` | Prepares a text-based ideal-point model | `stopwords.txt` | exploratory |
| `Code/Playground/A. Hidden Markov Model.ipynb` | Hidden Markov model trial | `pre_preprocessed_sample.json` | exploratory |
| `Code/Playground/Persian Semantic Embedding.ipynb` | Persian sentence embeddings | the pre and post samples | exploratory |
| `Code/Playground/Persian Semantic Embedding (backup).ipynb` | earlier version | same | superseded (80 differing lines) |

## Everything else

### Code files outside the project's data scope or exploratory

| File | What it is | Status |
|:---|:---|:---|
| `Code/1. Extracting Hashtags MAC.ipynb` | main sequence step 1: hashtag dictionaries and filters from `Preprocessing_Full_MAC_Sample/` | outside the project's data scope |
| `Code/2. MAC Specific Data Sets.ipynb` | main sequence step 2: count, timeline, network and profile dicts from the full processed sample | outside the project's data scope |
| `Code/2. MAC Specific Data Sets w Hashtag Filter.ipynb` | the same restricted by the hashtag filter | outside the project's data scope |
| `Code/3. MAC Descriptive Statistics.ipynb` | main sequence step 3: reply networks and descriptive statistics | outside the project's data scope |
| `Code/3. MAC Descriptive Statistics w Hashtag Filter.ipynb` | the same with the hashtag filter | outside the project's data scope |
| `Code/A. Text Encryption Example.ipynb` | demonstration of id encryption | exploratory |
| `Code/Backup Code/Copy of 1. Generate Sub-Data Sets.ipynb` | early sub-dataset builder (unprefixed outputs, not in the selected folders) | outside the project's data scope |
| `Code/Backup Code/Copy of 1. Generate Sub-Data Sets(1).ipynb` | variant of the above | outside the project's data scope |
| `Code/Backup Code/Copy of 2. Specific Data Sets.ipynb` | early count, timeline, network and profile dicts (unprefixed) | outside the project's data scope |
| `Code/Backup Code/Copy of 2. Specific Data Sets(1).ipynb` | variant, reads anonymized samples not in the selection | outside the project's data scope |
| `Code/Backup Code/Copy of 3. Descriptive Statistics.ipynb` | early general network | outside the project's data scope |
| `Code/Backup Code/Copy of A. Author Selection.ipynb` | early author ranking | outside the project's data scope |
| `Code/Backup Code/Copy of A. Gathering Examples.ipynb` | early example gathering for labelling; writes `hashtag_examples_short.csv` | outside the project's data scope |
| `Code/Latest Code Backup/1. Extracting Hashtags Sample.ipynb` | hashtag extraction on a sample | outside the project's data scope |
| `Code/Latest Code Backup/A. Classification Sample Code.ipynb` | sentiment and grouping sample code | exploratory |
| `Code/Playground/A. Political Emotions Homeostasis.ipynb` | emotion dynamics model | exploratory |
| `Code/Playground/Unsupervised Fine-Tunning.ipynb` | language-model fine-tuning trial | exploratory |
| `Code/Re Backup Code/Copy of 4_Network_Centrality_and_Power_Analysis.ipynb` | network centrality analysis | exploratory |
| `Code/Re Backup Code/Cyclical Homeostasis.ipynb` | emotion dynamics model | exploratory |
| `Code/Re Backup Code/Testing Examples.ipynb` | a single example tweet record pasted into a code cell (see the scan) | exploratory |
| `Data Sets/Exogenous Data Sets/Sanity Check.ipynb` | merges the exogenous protest and emotion tables | outside the project's data scope |
| `For Clustering/Word2Vec Embedding.ipynb` | word embeddings on the unprefixed preprocessed sample | exploratory |
| `Code/.ipynb_checkpoints/` | 15 checkpoint copies of notebooks above | outside the project's data scope |

### Data folders and documents not selected

| Item | What it is | Status |
|:---|:---|:---|
| `Data Sets/Preprocessing_Full_MAC_Sample/` | 94 processed daily files, August to December 2022 | outside the project's data scope (the full dataset) |
| `Data Sets/MAC Data Sets/` | dictionaries and networks of the main sequence | outside the project's data scope |
| `Data Sets/Big Sample/` | 18 raw-format `.jsonl` files | outside the project's data scope (raw) |
| `Data Sets/Networks/` | networks and dicts from the `_v2` samples | outside the project's data scope |
| `Data Sets/Exogenous Data Sets/` | protest-event and emotion tables | outside the project's data scope |
| `Data Sets/Embeddings/`, `Data Sets/Examples/` | embeddings; example CSVs for labelling | outside the project's data scope |
| `Models/` | genericity, political attitude and topic models | outside the project's data scope |
| `For Labeling/`, `For Network/`, `For Clustering/` data files, `Plots et al/` | labelling inputs, network exports, embeddings and model checkpoints, plot arrays and images | outside the project's data scope |
| `Code/Code Explanation`, `Code/Topic Modeling Notes`, `Feb_2024_Presentation`, `Planning and Notes`, `Ignacio Notes`, the slide deck, the HMM and topic-modelling PDF, the MAC data agreement | documents; the agreement is summarised in the private governance document | not code |

## What cannot be rerun

This repo does not reproduce any step that made the selected files. As far as the legacy code shows:

1. The MAC archive was obtained from the University of Southern California. The before window came as compressed `.ndjson.zst` parts, the after window as `.tar` files. None of it is on Drive or tracked here.
2. The Pre and Post processing notebooks wrote the samples and dicts, in the regimes described above, on a machine outside Drive. Which regime wrote each `_v2` file on Drive cannot be told from the code.
3. Two classifiers were trained on the hand labels (attitude: logistic regression; genericity: logistic regression, then a fine-tuned Persian BERT in `babaks_training_code.py`) and applied to the samples to write the predictions. The models are in `Models/`, not selected.
4. The merged and per-author dictionaries were built from the predictions.
5. The hand labels were made by people; the code holds only the gathering of examples.

Producers not found in the code: the `pre_` count, timeline and network dicts, `Pre_Network.*`, `pre_genericity_predicted_twits_dict.json`, `post_genericity_dict.json`, `post_preprocessed_sample_1/2/3.json`, `author_dictionary.json`, and the annotation files.

## Scan of the notebooks that matter

Code cells were scanned for keys, tokens, credentials, email addresses, handles and tweet text written as literals. Values are not reproduced anywhere tracked, and neither are their locations: the findings are in the private governance document (see `docs/DATA_GOVERNANCE.md`, Terms and open questions). Stored outputs were not read; most of these notebooks carry them.

## Counts

67 legacy WLF code files outside the checkpoint folder, recounted from the local mirror and checked against the saved listing: `Code/` 21 at the top level, `Code/Backup Code/` 15, `Code/Latest Code Backup/` 9, `Code/Re Backup Code/` 11, `Code/Playground/` 5, `For Clustering/` 5, `Data Sets/Exogenous Data Sets/` 1; plus 15 checkpoint copies in one summary line. 45 appear under "The notebooks that matter" and 22 under "Everything else". Selected: 58 files listed in the four folders (13, 18 less the excluded dictionary, 23, 5).
