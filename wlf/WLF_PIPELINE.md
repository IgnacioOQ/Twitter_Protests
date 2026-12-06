# WLF pipeline

The record of what the WLF pipeline does, what has been run, what the numbers are, and what is owed. Update the status block and the answer sheet on every recorded run (see [CLAUDE.md](../CLAUDE.md)).

## Status

**2026-12-05.** Data selected and stage map confirmed by Ignacio. The registry declares every input and every planned output. No stage notebook exists yet; nothing has been run on Colab.

**2026-12-06.** Environment check passed on Colab (`00/00`, run report `results/wlf/runs/00-00__20261206T065312Z.json`, commit 1da3bc4, clean): the clone, the Drive mount and the project folder work; 55 inputs declared, 0 present on Drive yet.

**2026-12-06.** Governance question 6 answered by Ignacio: the selected files may be stored in the project folder (shared with named people only) and processed on Colab; the answer is in the private governance document ([docs/DATA_GOVERNANCE.md](../docs/DATA_GOVERNANCE.md), Terms and open questions). Question 13 stays open; it does not affect what may be copied. The copy notebook `00/01` is written.

**Owed, in order:**
1. The copy of the selected files into `WLF/inputs/`: run `notebooks/00_setup/01_copy_inputs.ipynb` (Copy list, Runs owed).
2. Run the input census, `01/01`: written 2026-12-06 and tested on synthetic files of every input format.

## Where the pipeline starts

From the processed files selected on 2026-12-05, listed with their producers in [WLF_LEGACY.md](WLF_LEGACY.md), all in `Data Sets/` of the legacy folder "Iran Twitter":

- `Pre Data Sets/` and `Post Data Sets/`: the before and after windows of the study presented in February 2024, as processed samples, tweet dictionaries (all, with retweets or likes, random 10%, top 10%) and count, timeline, network and profile dictionaries;
- `Predictions/`: political attitude and genericity per tweet, the merged dictionaries, author dictionaries and topic-model corpora;
- `Annotated Data/`: the hand labels and a Persian stopword list.

The anonymization dictionary, the legacy encryption keys and the trained models are not selected.

**How they were made, and what is not reproduced here.** The Mahsa Amini Corpus was obtained from the University of Southern California. Processing notebooks, run outside Drive, wrote the samples in four regimes of anonymization (WLF_LEGACY.md); classifiers trained on the hand labels wrote the predictions. None of these steps can be rerun from this repo.

**What identifies people.** None of the selected files can be treated as anonymized: tweet ids and text are raw in most of them, and the rest are encrypted reversibly. Ignacio approved keeping the selection on 2026-12-05 (Decisions).

**The windows.** By the February 2024 presentation: the week before Mahsa Amini's death on 2022-09-16, as a baseline, and a week at the height of the protests, when the government executed dissidents (December 2022). The exact dates are not in the legacy code; the input census records the earliest and latest date of each sample.

## Answer sheet

Every number names the run report it came from. Until a new run exists, the legacy number is entered and marked. Source of the legacy numbers: `Feb_2024_Presentation` in the legacy folder.

| Stage | Quantity | Value | Run report | Notebook | Commit |
|:---|:---|:---|:---|:---|:---|
| 01 inputs | tweets in the studied snapshot | about 14 million (legacy, not re-verified) | | | |
| 01 inputs | tweets per window | about 7 million each (legacy, not re-verified) | | | |
| 01 inputs | tweets and authors in each selected sample | not recorded in the legacy material | | | |
| 03 attitude | before/after shares by attitude and genericity | not recorded as numbers in the legacy material (figures only) | | | |
| Annotation | documents annotated | about 1,500 (legacy, not re-verified) | | | |
| Annotation | attitude labels / genericity labels | 1,290 / 1,390 (legacy, not re-verified) | | | |
| Annotation | attitude macro-F1, logistic regression, one-third hold-out | 0.91 (legacy, not re-verified) | | | |
| Annotation | genericity macro-F1, fine-tuned Persian BERT, 10% test set | 0.64 (legacy, not re-verified) | | | |

## Stages

Each stage reads only selected inputs or an earlier stage's outputs. Methods the BLM pipeline also needs go through `src/common` and are marked **shared**; the functions are named here and written when the stage is built. Persian text handling is WLF-specific.

### 01 Inputs

- **Purpose.** Prove the copied files are there and readable, and record what they hold before anything uses them.
- **Method.** For each input key: `require()` it, count records, distinct authors and distinct tweets, and the earliest and latest date. Counts only.
- **Notebook.** `01_inputs/01_input_census.ipynb` (`01/01`).
- **Reads.** All 54 input keys. **Writes.** The run report only.
- **Shared.** `src.common.census.count_records` (**shared**).

### 02 Descriptives

- **Purpose.** How much was said, by how many, and who retweeted whom, before and after.
- **Method.** Counts, engagement and daily timelines from the v1 samples (`pre_preprocessed_sample`, `post_preprocessed_sample`, the files the presented results rest on); retweet networks for each window from the with-retweets dictionaries.
- **Notebooks.** `02_descriptives/01_counts_timelines.ipynb` (`02/01`), `02_descriptives/02_retweet_networks.ipynb` (`02/02`).
- **Reads.** `pre_preprocessed_sample`, `post_preprocessed_sample`, `pre_withretweets_twits_dict`, `post_withretweets_twits_dict`. **Writes.** `counts_by_window`, `retweet_networks`.
- **Shared.** `src.common.timeseries.daily_counts` and `src.common.networks.retweet_network` (**shared**).

### 03 Attitude

- **Purpose.** The presented result: attitudes before and after, and attitude crossed with genericity.
- **Method.** From the legacy predictions, as in `A. Classification Plotting and Some Stats`: shares by attitude (pro-protest, pro-government, other) and by genericity (generic, specific, mixed) in each window; normality tests (D'Agostino, Shapiro), paired t-tests between attitude groups and one-way ANOVA, chi-square on the contingency tables, and Spearman correlation of genericity with attention metrics. The legacy predictions are used as they are; no classifier is retrained (decision of 2026-12-05).
- **Notebook.** `03_attitude/01_before_after.ipynb` (`03/01`).
- **Reads.** `predictions_full_dict_json`, `predictions_political_predicted_twits_dict_v2`. **Writes.** `attitude_genericity_by_window`.
- **Shared.** None; the attitude and genericity labels exist only for WLF.

### 04 Authors

- **Purpose.** Who holds which attitude, and how attitudes sit in the network.
- **Method.** As in `A. Author Post-Classification Profiling`: per author, the shares of tweets predicted pro-protest, pro-government and other; k-means on those shares gives an author label; the author network is annotated with the labels.
- **Notebook.** `04_authors/01_author_profiles.ipynb` (`04/01`).
- **Reads.** `predictions_political_predicted_twits_dict_v3_json`, `retweet_networks`. **Writes.** `author_profiles`, `labeled_author_network`.
- **Shared.** The network annotation uses `src.common.networks` (**shared**); the profiling is WLF-specific.

### 05 Topics

- **Purpose.** What each side talked about, before and after.
- **Method.** LDA with gensim `LdaMulticore`, `alpha=0.1`, `eta=0.1`, 5 topics, coherence by `u_mass`, as in `A. Topic Modeling`, on the legacy corpus with the Persian stopword list.
- **Notebook.** `05_topics/01_lda_topics.ipynb` (`05/01`).
- **Reads.** `predictions_big_corpus`, `predictions_sentences_corpus`, `predictions_author_dictionary_pkl`, `annotated_stopwords`. **Writes.** `lda_models`, `topic_shares`.
- **Shared.** None yet. The BLM pipeline's legacy topic models are NMF, not LDA; whether both cases should use one method is an open question for the comparison.

### 06 Hidden Markov model

- **Purpose.** Latent states in the before-window discourse. Added at Ignacio's request on 2026-12-05.
- **Method.** As in `Playground/A. Hidden Markov Model`: `hmmlearn` Gaussian HMMs, first checked on sequences sampled from a known model (`random_state=42`), then fitted to series from the before-window sample. The legacy notebook is a trial; the series and the number of states are to be fixed when the stage is built.
- **Notebook.** `06_hmm/01_hidden_markov_model.ipynb` (`06/01`).
- **Reads.** `pre_preprocessed_sample`. **Writes.** `hmm_states`.
- **Shared.** None.

### 07 Political emotions

- **Purpose.** A model of political emotions as a homeostatic system. Added at Ignacio's request on 2026-12-05.
- **Method.** As in `Playground/A. Political Emotions Homeostasis`: a simulated emotion level with hidden states, external shocks and noise, controlled by a Q-learning agent and compared with a PID controller. **It reads no data**; it produces figures of the model only.
- **Notebook.** `07_emotions/01_homeostasis_model.ipynb` (`07/01`).
- **Reads.** Nothing. **Writes.** `emotions_model_figures`.
- **Shared.** None.

### 08 Persian embeddings

- **Purpose.** Sentence embeddings of the samples, for exploring their structure. Added at Ignacio's request on 2026-12-05.
- **Method.** As in `Playground/Persian Semantic Embedding`: HooshvareLab ParsBERT (`bert-base-parsbert-uncased`; the notebook also loads `bert-fa-base-uncased`), mean-pooled sentence embeddings, t-SNE to three dimensions (`perplexity=10`, `random_state=0`) for inspection.
- **Notebook.** `08_embeddings/01_persian_embeddings.ipynb` (`08/01`).
- **Reads.** `pre_preprocessed_sample`, `post_preprocessed_sample`. **Writes.** `sample_embeddings`.
- **Shared.** None; Persian models are WLF-specific.

Inputs no planned stage reads: the `_v2` samples and dictionaries, the split samples, the count, timeline, network and profile dictionaries, `Pre_Network`, most prediction files, and the annotation files other than the stopwords. They are selected, but nothing depends on them yet.

## Annotation and models

Recorded from the legacy material; the models themselves are not selected and are not reproduced.

- **Label sets.** Political attitude per tweet: pro-protest, pro-government, unrelated or unclear. Genericity per sentence: generic or specific, aggregated per tweet to generic, specific or mixed.
- **How many.** About 1,500 documents annotated; 1,290 usable attitude labels and 1,390 genericity labels.
- **Who annotated.** Not recorded in the legacy material.
- **Interrater agreement.** Computed for both dimensions according to the presentation; the values are not recorded.
- **Attitude model.** Logistic regression on bag-of-words features (`CountVectorizer`), two-thirds training, one-third held out without a fixed seed. Reported unweighted macro-F1 0.91 (per class F1: unrelated 0.90, pro-protest 0.89, pro-government 0.94).
- **Genericity model.** A fine-tuned `HooshvareLab/bert-base-parsbert-uncased`, 3 epochs, 80% training, 10% validation, 10% test (`babaks_training_code.py`). Reported unweighted macro-F1 0.64 (specific 0.74, generic 0.65, mixed 0.53). A logistic-regression genericity model also exists (`A. Genericity Classification Training`).
- **Which predictions the selected files hold.** Attitude from the logistic regression (`political_predicted_*`); genericity from the logistic regression (`genericity_predicted_twits_dict`) and from the BERT model (`post_genericity_predicted_*`), merged in the `FULL_*` files.

## Decisions

| Date | Decision | Rejected alternative | By |
|:---|:---|:---|:---|
| 2026-12-05 | The project uses only some of the already-processed data, not the raw collections and not the full datasets. No stage may depend on raw or full data. Only the selected files are copied into the new Drive folder. | Working from the full processed MAC sample, as the legacy main sequence does | Ignacio |
| 2026-12-05 | Selected processed files: `Pre Data Sets/`, `Post Data Sets/` (without the anonymization dictionary), `Predictions/` and `Annotated Data/` in `Data Sets/` of the legacy folder "Iran Twitter". | Narrowing to the aggregate dictionaries | Ignacio |
| 2026-12-05 | **Approved in writing:** keep the selection although none of its files can be treated as anonymized. This covers the inventory, the registry and the copy list; copying still waits for open questions 6 and 13. | Pausing WLF until the data questions are answered | Ignacio |
| 2026-12-06 | Governance question 6 answered: the selected files may be stored in the project folder and processed on Colab, so the copy goes ahead; question 13 stays open and does not block it. The full answer is in the private governance document. | Waiting for both questions | Ignacio |
| 2026-12-06 | `Annotated Data/aggregated_annotations`, a native Google Sheet, leaves the selection (55 to 54 inputs). Colab cannot copy a Sheet as a file, and the legacy code reads only its sibling `aggregated_annotations.csv`, which stays. | Exporting the Sheet by hand | Ignacio |
| 2026-12-05 | Stage map: 01 inputs, 02 descriptives, 03 attitude, 04 authors, 05 topics, 06 hidden Markov model, 07 political emotions, 08 Persian embeddings. | Descriptives and attitude only | Ignacio |
| 2026-12-05 | Use the legacy predictions as they are; no classifier is retrained. | A stage retraining attitude and genericity on the annotations | Ignacio |

## Runs owed

| Run | Notebook | Why |
|:---|:---|:---|
| Copy the inputs | `notebooks/00_setup/01_copy_inputs.ipynb` | Copies the 54 selected files from the legacy folder into `inputs/`. Dry run first, then `SMOKE_TEST = False`. |
| Input census | `notebooks/01_inputs/01_input_census.ipynb` | First stage, after the copy. Smoke run, then the full run on a high-RAM runtime. |

## Copy list

Copied from the legacy folder into `My Drive/Colab Projects/Twitter Protests/WLF/` once governance question 6 was answered (2026-12-06). The selected processed files and nothing else: never the anonymization dictionary, never a key. The registry keys are the same as in `src/wlf/paths.py` and in the table in `docs/DATA_GOVERNANCE.md`. The two images and the Gephi project in `Pre Data Sets/` are not data and are not copied.

| Registry key | Legacy file (folder "Iran Twitter") | Destination under `WLF/` |
|:---|:---|:---|
| `pre_basic_counts_dict` | `Data Sets/Pre Data Sets/pre_basic_counts_dict.pkl` | `inputs/pre/pre_basic_counts_dict.pkl` |
| `pre_genericity_predicted_twits_dict` | `Data Sets/Pre Data Sets/pre_genericity_predicted_twits_dict.json` | `inputs/pre/pre_genericity_predicted_twits_dict.json` |
| `pre_network_gml` | `Data Sets/Pre Data Sets/Pre_Network.gml` | `inputs/pre/Pre_Network.gml` |
| `pre_network_json` | `Data Sets/Pre Data Sets/Pre_Network.json` | `inputs/pre/Pre_Network.json` |
| `pre_network_dict` | `Data Sets/Pre Data Sets/pre_network_dict.pkl` | `inputs/pre/pre_network_dict.pkl` |
| `pre_preprocessed_sample` | `Data Sets/Pre Data Sets/pre_preprocessed_sample.json` | `inputs/pre/pre_preprocessed_sample.json` |
| `pre_preprocessed_sample_v2` | `Data Sets/Pre Data Sets/pre_preprocessed_sample_v2.json` | `inputs/pre/pre_preprocessed_sample_v2.json` |
| `pre_timeline_dict` | `Data Sets/Pre Data Sets/pre_timeline_dict.pkl` | `inputs/pre/pre_timeline_dict.pkl` |
| `pre_withretweets_twits_dict` | `Data Sets/Pre Data Sets/pre_withretweets_twits_dict.json` | `inputs/pre/pre_withretweets_twits_dict.json` |
| `pre_withretweets_twits_dict_v2` | `Data Sets/Pre Data Sets/pre_withretweets_twits_dict_v2.json` | `inputs/pre/pre_withretweets_twits_dict_v2.json` |
| `post_authors_profile_dict` | `Data Sets/Post Data Sets/post_authors_profile_dict.pkl` | `inputs/post/post_authors_profile_dict.pkl` |
| `post_basic_counts_dict` | `Data Sets/Post Data Sets/post_basic_counts_dict.pkl` | `inputs/post/post_basic_counts_dict.pkl` |
| `post_network_dict` | `Data Sets/Post Data Sets/post_network_dict.pkl` | `inputs/post/post_network_dict.pkl` |
| `post_preprocessed_sample` | `Data Sets/Post Data Sets/post_preprocessed_sample.json` | `inputs/post/post_preprocessed_sample.json` |
| `post_preprocessed_sample_1` | `Data Sets/Post Data Sets/post_preprocessed_sample_1.json` | `inputs/post/post_preprocessed_sample_1.json` |
| `post_preprocessed_sample_2` | `Data Sets/Post Data Sets/post_preprocessed_sample_2.json` | `inputs/post/post_preprocessed_sample_2.json` |
| `post_preprocessed_sample_3` | `Data Sets/Post Data Sets/post_preprocessed_sample_3.json` | `inputs/post/post_preprocessed_sample_3.json` |
| `post_preprocessed_sample_v2` | `Data Sets/Post Data Sets/post_preprocessed_sample_v2.json` | `inputs/post/post_preprocessed_sample_v2.json` |
| `post_processed_file_list` | `Data Sets/Post Data Sets/post_processed_file_list` | `inputs/post/post_processed_file_list` |
| `post_randomtenpercent_twits_dict` | `Data Sets/Post Data Sets/post_randomtenpercent_twits_dict.json` | `inputs/post/post_randomtenpercent_twits_dict.json` |
| `post_randomtenpercent_twits_dict_v2` | `Data Sets/Post Data Sets/post_randomtenpercent_twits_dict_v2.json` | `inputs/post/post_randomtenpercent_twits_dict_v2.json` |
| `post_timeline_dict` | `Data Sets/Post Data Sets/post_timeline_dict.pkl` | `inputs/post/post_timeline_dict.pkl` |
| `post_toptenpercent_twits_dict` | `Data Sets/Post Data Sets/post_toptenpercent_twits_dict.json` | `inputs/post/post_toptenpercent_twits_dict.json` |
| `post_toptenpercent_twits_dict_v2` | `Data Sets/Post Data Sets/post_toptenpercent_twits_dict_v2.json` | `inputs/post/post_toptenpercent_twits_dict_v2.json` |
| `post_withlikes_twits_dict_v2` | `Data Sets/Post Data Sets/post_withlikes_twits_dict_v2.json` | `inputs/post/post_withlikes_twits_dict_v2.json` |
| `post_withretweets_twits_dict` | `Data Sets/Post Data Sets/post_withretweets_twits_dict.json` | `inputs/post/post_withretweets_twits_dict.json` |
| `post_withretweets_twits_dict_v2` | `Data Sets/Post Data Sets/post_withretweets_twits_dict_v2.json` | `inputs/post/post_withretweets_twits_dict_v2.json` |
| `predictions_author_dictionary_json` | `Data Sets/Predictions/author_dictionary.json` | `inputs/predictions/author_dictionary.json` |
| `predictions_author_dictionary_pkl` | `Data Sets/Predictions/author_dictionary.pkl` | `inputs/predictions/author_dictionary.pkl` |
| `predictions_big_corpus` | `Data Sets/Predictions/big_corpus.pkl` | `inputs/predictions/big_corpus.pkl` |
| `predictions_full_dict_json` | `Data Sets/Predictions/FULL_dict.json` | `inputs/predictions/FULL_dict.json` |
| `predictions_full_dict_pkl` | `Data Sets/Predictions/FULL_dict.pkl` | `inputs/predictions/FULL_dict.pkl` |
| `predictions_full_genericity_dict` | `Data Sets/Predictions/FULL_genericity_dict.pkl` | `inputs/predictions/FULL_genericity_dict.pkl` |
| `predictions_full_genericity_predicted_twits_dict` | `Data Sets/Predictions/FULL_genericity_predicted_twits_dict.json` | `inputs/predictions/FULL_genericity_predicted_twits_dict.json` |
| `predictions_genericity_predicted_twits_dict` | `Data Sets/Predictions/genericity_predicted_twits_dict.json` | `inputs/predictions/genericity_predicted_twits_dict.json` |
| `predictions_labeled_author_dictionary` | `Data Sets/Predictions/labeled_author_dictionary.pkl` | `inputs/predictions/labeled_author_dictionary.pkl` |
| `predictions_political_predicted_twits_dict_v2` | `Data Sets/Predictions/political_predicted_twits_dict_v2.pkl` | `inputs/predictions/political_predicted_twits_dict_v2.pkl` |
| `predictions_political_predicted_twits_dict_v3_json` | `Data Sets/Predictions/political_predicted_twits_dict_v3.json` | `inputs/predictions/political_predicted_twits_dict_v3.json` |
| `predictions_political_predicted_twits_dict_v3_pkl` | `Data Sets/Predictions/political_predicted_twits_dict_v3.pkl` | `inputs/predictions/political_predicted_twits_dict_v3.pkl` |
| `predictions_post_full_dict_json` | `Data Sets/Predictions/post_FULL_dict.json` | `inputs/predictions/post_FULL_dict.json` |
| `predictions_post_full_dict_pkl` | `Data Sets/Predictions/post_FULL_dict.pkl` | `inputs/predictions/post_FULL_dict.pkl` |
| `predictions_post_genericity_dict` | `Data Sets/Predictions/post_genericity_dict.json` | `inputs/predictions/post_genericity_dict.json` |
| `predictions_post_genericity_predicted_twits_dict_json` | `Data Sets/Predictions/post_genericity_predicted_twits_dict.json` | `inputs/predictions/post_genericity_predicted_twits_dict.json` |
| `predictions_post_genericity_predicted_twits_dict_pkl` | `Data Sets/Predictions/post_genericity_predicted_twits_dict.pkl` | `inputs/predictions/post_genericity_predicted_twits_dict.pkl` |
| `predictions_post_genericity_predicted_twits_dict_1` | `Data Sets/Predictions/post_genericity_predicted_twits_dict_1.json` | `inputs/predictions/post_genericity_predicted_twits_dict_1.json` |
| `predictions_post_genericity_predicted_twits_dict_2` | `Data Sets/Predictions/post_genericity_predicted_twits_dict_2.json` | `inputs/predictions/post_genericity_predicted_twits_dict_2.json` |
| `predictions_post_genericity_predicted_twits_dict_3` | `Data Sets/Predictions/post_genericity_predicted_twits_dict_3.json` | `inputs/predictions/post_genericity_predicted_twits_dict_3.json` |
| `predictions_pre_genericity_predicted_twits_dict` | `Data Sets/Predictions/pre_genericity_predicted_twits_dict.json` | `inputs/predictions/pre_genericity_predicted_twits_dict.json` |
| `predictions_sentences_corpus` | `Data Sets/Predictions/sentences_corpus.pkl` | `inputs/predictions/sentences_corpus.pkl` |
| `predictions_sorted_twit_list` | `Data Sets/Predictions/sorted_twit_list.pkl` | `inputs/predictions/sorted_twit_list.pkl` |
| `annotated_aggregated_annotations_csv` | `Data Sets/Annotated Data/aggregated_annotations.csv` | `inputs/annotated/aggregated_annotations.csv` |
| `annotated_hashtag_examples_labeled` | `Data Sets/Annotated Data/hashtag_examples_labeled.xlsx` | `inputs/annotated/hashtag_examples_labeled.xlsx` |
| `annotated_political_attitude_labeled` | `Data Sets/Annotated Data/Political_Attitude_Labeled.xlsx` | `inputs/annotated/Political_Attitude_Labeled.xlsx` |
| `annotated_stopwords` | `Data Sets/Annotated Data/stopwords.txt` | `inputs/annotated/stopwords.txt` |

**Hand-over.** Notebook `00/01` (`notebooks/00_setup/01_copy_inputs.ipynb`, shared logic in `src/common/legacy_copy.py`) makes the copy on Colab, Drive to Drive. It finds the legacy folder by name within four levels of the top of the owner's Drive, creates the destination folders, and copies each file above, reading the legacy folder only. Run it first as it is (`SMOKE_TEST = True`: a dry run that checks every source), then with `SMOKE_TEST = False`. Its run report is the record of the copy; cite it here with the date.

- Question 6 answered: 2026-12-06.
- Files copied: not yet.

## Drive tree

Generated from the registry in `src/wlf/paths.py`; do not edit by hand. Each file carries the notebook that writes it in brackets.

<!-- drive-tree:begin (generated by tools/render_drive_tree.py) -->
```text
WLF/
├── inputs/
│   ├── pre/
│   │   ├── pre_basic_counts_dict.pkl                    [legacy copy]
│   │   ├── pre_genericity_predicted_twits_dict.json     [legacy copy]
│   │   ├── Pre_Network.gml                              [legacy copy]
│   │   ├── Pre_Network.json                             [legacy copy]
│   │   ├── pre_network_dict.pkl                         [legacy copy]
│   │   ├── pre_preprocessed_sample.json                 [legacy copy]
│   │   ├── pre_preprocessed_sample_v2.json              [legacy copy]
│   │   ├── pre_timeline_dict.pkl                        [legacy copy]
│   │   ├── pre_withretweets_twits_dict.json             [legacy copy]
│   │   └── pre_withretweets_twits_dict_v2.json          [legacy copy]
│   ├── post/
│   │   ├── post_authors_profile_dict.pkl                [legacy copy]
│   │   ├── post_basic_counts_dict.pkl                   [legacy copy]
│   │   ├── post_network_dict.pkl                        [legacy copy]
│   │   ├── post_preprocessed_sample.json                [legacy copy]
│   │   ├── post_preprocessed_sample_1.json              [legacy copy]
│   │   ├── post_preprocessed_sample_2.json              [legacy copy]
│   │   ├── post_preprocessed_sample_3.json              [legacy copy]
│   │   ├── post_preprocessed_sample_v2.json             [legacy copy]
│   │   ├── post_processed_file_list                     [legacy copy]
│   │   ├── post_randomtenpercent_twits_dict.json        [legacy copy]
│   │   ├── post_randomtenpercent_twits_dict_v2.json     [legacy copy]
│   │   ├── post_timeline_dict.pkl                       [legacy copy]
│   │   ├── post_toptenpercent_twits_dict.json           [legacy copy]
│   │   ├── post_toptenpercent_twits_dict_v2.json        [legacy copy]
│   │   ├── post_withlikes_twits_dict_v2.json            [legacy copy]
│   │   ├── post_withretweets_twits_dict.json            [legacy copy]
│   │   └── post_withretweets_twits_dict_v2.json         [legacy copy]
│   ├── predictions/
│   │   ├── author_dictionary.json                       [legacy copy]
│   │   ├── author_dictionary.pkl                        [legacy copy]
│   │   ├── big_corpus.pkl                               [legacy copy]
│   │   ├── FULL_dict.json                               [legacy copy]
│   │   ├── FULL_dict.pkl                                [legacy copy]
│   │   ├── FULL_genericity_dict.pkl                     [legacy copy]
│   │   ├── FULL_genericity_predicted_twits_dict.json    [legacy copy]
│   │   ├── genericity_predicted_twits_dict.json         [legacy copy]
│   │   ├── labeled_author_dictionary.pkl                [legacy copy]
│   │   ├── political_predicted_twits_dict_v2.pkl        [legacy copy]
│   │   ├── political_predicted_twits_dict_v3.json       [legacy copy]
│   │   ├── political_predicted_twits_dict_v3.pkl        [legacy copy]
│   │   ├── post_FULL_dict.json                          [legacy copy]
│   │   ├── post_FULL_dict.pkl                           [legacy copy]
│   │   ├── post_genericity_dict.json                    [legacy copy]
│   │   ├── post_genericity_predicted_twits_dict.json    [legacy copy]
│   │   ├── post_genericity_predicted_twits_dict.pkl     [legacy copy]
│   │   ├── post_genericity_predicted_twits_dict_1.json  [legacy copy]
│   │   ├── post_genericity_predicted_twits_dict_2.json  [legacy copy]
│   │   ├── post_genericity_predicted_twits_dict_3.json  [legacy copy]
│   │   ├── pre_genericity_predicted_twits_dict.json     [legacy copy]
│   │   ├── sentences_corpus.pkl                         [legacy copy]
│   │   └── sorted_twit_list.pkl                         [legacy copy]
│   └── annotated/
│       ├── aggregated_annotations.csv                   [legacy copy]
│       ├── hashtag_examples_labeled.xlsx                [legacy copy]
│       ├── Political_Attitude_Labeled.xlsx              [legacy copy]
│       └── stopwords.txt                                [legacy copy]
├── data/
│   ├── 02_descriptives/
│   │   ├── counts_by_window.csv                         [02/01]
│   │   └── retweet_networks/                            [02/02]
│   ├── 03_attitude/
│   │   └── attitude_genericity_by_window.csv            [03/01]
│   ├── 04_authors/
│   │   ├── author_profiles.parquet                      [04/01]
│   │   └── labeled_author_network.graphml               [04/01]
│   ├── 05_topics/
│   │   └── topic_shares_by_attitude_window.csv          [05/01]
│   ├── 06_hmm/
│   │   └── hmm_states.csv                               [06/01]
│   └── 08_embeddings/
│       └── sample_embeddings.npy                        [08/01]
├── models/
│   └── 05_topics/                                       [05/01]
├── figures/
│   └── 07_emotions/                                     [07/01]
└── runs/                                                [every notebook]
```
<!-- drive-tree:end -->

## Legacy to new

The legacy inventory is [WLF_LEGACY.md](WLF_LEGACY.md); the legacy code is mirrored locally, untracked, in `_local/legacy/wlf/`.

| Legacy notebook or file | New notebook or registry key | Note |
|:---|:---|:---|
| `Data Sets/Pre Data Sets/*`, `Post Data Sets/*`, `Predictions/*`, `Annotated Data/*` | the 54 input keys | copied, not reproduced |
| `Code/Latest Code Backup/A. Networks`, `Code/Re Backup Code/3. Post Descriptive Statistics` | `02/01`, `02/02` | |
| `Code/A. Classification Plotting and Some Stats` | `03/01` | the presented results |
| `Code/A. Author Post-Classification Profiling` | `04/01` | |
| `Code/A. Topic Modeling` | `05/01` | |
| `Code/Playground/A. Hidden Markov Model` | `06/01` | |
| `Code/Playground/A. Political Emotions Homeostasis` | `07/01` | |
| `Code/Playground/Persian Semantic Embedding` | `08/01` | |
| Classifier training and prediction notebooks | not ported | predictions used as they are |
