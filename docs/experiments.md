# Experiments Log - Misinformation Radar

Label coding for all experiments: **1 = Fake (positive class), 0 = Real**. Random seed: 42.

---

## Stage 1 - ISOT: loading, cleaning and EDA

**Notebook:** `notebooks/01_data_exploration.ipynb`  |  **Output:** `data/processed/isot_clean.csv`

### Run 1 (first run, before removing extra source clues)

| Item | Value |
|---|---|
| Rows loaded (Fake + True) | 44,898 (Fake 23,481, Real 21,417) |
| Rows removed: empty text | 631 (630 Fake, 1 Real) |
| Rows removed: fewer than 5 words after cleaning | 143 |
| Texts with a `(Reuters)` prefix (Real / Fake) | 21,190 / 3 (98.9% of real articles) |
| Conflicting-label texts removed | 0 |
| Duplicates removed | 5,576 |
| Final rows | 38,548 (Fake 17,359, Real 21,189) |
| Rows lost by class | Fake 6,122 (26.1%), Real 228 (1.1%) |
| Rows with unparseable date (raw data) | 10 (all Fake; dates were website links) |
| Class balance after cleaning | Real 55.0%, Fake 45.0% |

> Note: the log line `reuters_prefix_removed = 42,697` in the first run is **not** a valid prefix count (it also counted whitespace changes). Use the 21,190 / 3 numbers above.

### Findings (data leakage and bias)

| # | Finding | Evidence | Decision |
|---|---|---|---|
| 1 | `subject` separates the classes perfectly | Fake subjects (News, politics, left-news, Government News, US_News, Middle-east) never appear in Real; Real subjects (politicsNews, worldnews) never appear in Fake | Never use `subject` as a feature |
| 2 | Real articles carry a Reuters tag | 98.9% of real articles contain `(Reuters)` in the first 150 characters; 1.4% of fake articles mention Reuters | Remove the prefix and the word "Reuters" |
| 3 | A fake-news source name is in the text | 737 fake articles start with the word "21st" (almost certainly "21st Century Wire"; the updated notebook counts it exactly) | Remove it (done in the updated notebook) |
| 4 | Fake and real cover different periods | Real articles start in 2016 and spike in Sept-Dec 2017; fake articles start in 2015 | Never use `date` as a feature |
| 5 | Strong style differences | Mean headline length: Fake 14.3 words, Real 10.0 words; mean exclamation marks per article: Fake 0.745, Real 0.062; mean article length (Run 1 values, before image credits were removed): Fake 427 words, Real 381 words | Keep as real patterns, but remember they may reflect the source, not truthfulness |
| 6 | Reporting words dominate Real | "said" and "told" are top Real words; "image" and "twitter" appear among top Fake words | Check again in the model coefficients (Stage 2) |
| 7 | Image credits and links appear almost only in Fake articles | "Featured image": 7,673 Fake vs 0 Real; "Image/Photo/Video via": 6,745 vs 1; pic.twitter.com: 3,474 vs 0; URLs: 3,358 vs 41; "21st Century Wire": 1,254 vs 0 | Removed from the text (notebook 01, Run 2) |

### Run 2 (updated notebook with extra source-clue removal)

| Item | Value |
|---|---|
| Rows loaded (Fake + True) | 44,898 (Fake 23,481, Real 21,417) |
| Rows removed: empty text | 631 |
| Rows removed: fewer than 5 words after cleaning | 143 |
| Texts with a `(Reuters)` prefix (Real / Fake) | 21,158 / 2 |
| Texts mentioning "21st Century Wire" (Real / Fake) | 0 / 1,254 |
| Conflicting-label texts removed | 0 |
| Duplicates removed | 5,576 |
| Final rows | 38,548 (Fake 17,359, Real 21,189) |
| Rows lost by class | Fake 6,122 (26.1%), Real 228 (1.1%) |
| Rows with unparseable date | 1 |


Source-clue counts before removal:

```
                        Real  Fake
clue                              
(Reuters) prefix       21158     2
word 'Reuters...'      21378   322
21st Century Wire          0  1254
Featured image ...         0  7673
Image/Photo/Video via      1  6745
pic.twitter.com link       0  3474
URL                       41  3358
```

---

## Stage 2 - ISOT baseline (TF-IDF + Logistic Regression)

**Notebook:** `notebooks/02_baseline_model.ipynb`

| Item | Value |
|---|---|
| Train / test size | 30,838 / 7,710 (split saved in `data/processed/isot_split.csv`) |
| Majority-class baseline (accuracy / F1) | 0.5497 / 0.0000 |
| CV F1, 5-fold on train (mean +/- std) | 0.9786 +/- 0.0004 |
| Test accuracy | 0.9786 |
| Test precision (Fake) | 0.9882 |
| Test recall (Fake) | 0.9640 |
| Test F1 (Fake) | 0.9759 |
| Test ROC-AUC | 0.9979 |
| Confusion matrix (TN, FP, FN, TP) | 4198, 40, 125, 3347 |
| Top words towards FAKE | video, just, gop, read, watch, america, obama, like, president trump, president obama, hillary, fact |
| Top words towards REAL | said, president donald, wednesday, tuesday, thursday, friday, monday, republican, nov, said statement, minister, spokesman |
| Misclassified test articles | 165 of 7,710 |


### Findings

| # | Finding | Evidence | Decision |
|---|---|---|---|
| 8 | The ISOT baseline learns source style and topic, not truthfulness | Top Fake words: video, watch, read, breaking, gop, obama, hillary; top Real words: said, told, spokesman, weekday names, "president donald" (Fake uses "president trump") | Cannot be removed by cleaning; measure the effect with cross-dataset tests (Stage 3) |
| 9 | Honest ISOT score after removing source clues and duplicates | Accuracy 0.9786, F1 0.9759, ROC-AUC 0.9979; CV F1 0.9786 +/- 0.0004 (no overfitting) | Treat as a baseline, not the final result |
---


## Stage 3: WELFake cleaning, overlap with ISOT, first cross-dataset test

| Item | Value |
|---|---|
| Rows loaded | 72,134 (Fake 37,106, Real 35,028) |
| Label coding verified | 1 = Fake, 0 = Real (Reuters tag in 60.5% of label 0 vs 0.0% of label 1) |
| Rows removed: missing text | 783 |
| Titles with an outlet name removed | 8,778 |
| Rows removed: fewer than 5 words | 223 |
| Conflicting-label texts | 1 |
| Duplicates (and conflicts) removed | 8,587 |
| Rows after cleaning | 62,541 |
| Articles also in ISOT (exact / prefix / total) | 38,548 / 37,843 / 38,559 (61.7%) |
| External test set (WELFake not in ISOT) | 23,982 (Fake 10,559, Real 13,423) |


## Stage 3b

| Item | ISOT test | WELFake external (not in ISOT) |
|---|---|---|
| Articles | 7,710 | 23,982 |
| Accuracy | 0.9786 (95% CI 0.9752 to 0.9816) | 0.5668 (95% CI 0.5606 to 0.5731) |
| F1 (Fake) | 0.9759 (95% CI 0.9722 to 0.9794) | 0.6374 (95% CI 0.6312 to 0.6441) |
| Precision (Fake) | 0.9882 | 0.5047 |
| Recall (Fake) | 0.9640 | 0.8649 |
| ROC-AUC | 0.9979 | 0.6618 |
| Confusion matrix on WELFake (TN, FP, FN, TP) | | 4460, 8963, 1426, 9133 |

| Gap (ISOT - WELFake) | value (95% CI) |
|---|---|
| Accuracy drop | 0.4118 (95% CI 0.4045 to 0.4184) |
| F1 drop | 0.3385 (95% CI 0.3311 to 0.3454) |

| WELFake subgroup | n | accuracy | recall Fake | recall Real |
|---|---|---|---|---|
| ALL | 23,982 | 0.5668 | 0.8649 | 0.3323 |
| true class: Real | 13,423 | 0.3323 | nan | 0.3323 |
| true class: Fake | 10,559 | 0.8649 | 0.8649 | nan |
| with (Reuters) tag | 19 | 0.9474 | 0.0 | 1.0 |
| without (Reuters) tag | 23,963 | 0.5665 | 0.865 | 0.3314 |
| length: shortest 25% | 6,013 | 0.68 | 0.8592 | 0.2883 |
| length: short-mid | 5,982 | 0.5665 | 0.8413 | 0.3353 |
| length: long-mid | 5,994 | 0.5163 | 0.8635 | 0.351 |
| length: longest 25% | 5,993 | 0.5039 | 0.9167 | 0.3316 |


### Findings

| # | Finding | Evidence | Decision |
|---|---|---|---|
| 10 | WELFake contains essentially all of ISOT | 38,548 WELFake articles match the 38,548 clean ISOT articles exactly; ISOT is 61.7% of cleaned WELFake | Use only the 23,982 non-overlapping WELFake articles as the external test set |
| 11 | WELFake documentation says 0 = fake, but the data shows 1 = fake | Page says 0 = fake, but label 1 has 37,106 rows (the fake count in the paper); (Reuters) tag in 60.5% of label 0 vs 0.0% of label 1; labels agree with ISOT on shared articles | Keep 1 = Fake, 0 = Real; no flipping needed |
| 12 | The ISOT-trained model does not generalise to WELFake | Accuracy 0.9786 -> 0.5668 (drop 0.4118, 95% CI 0.4045 to 0.4184); F1 0.9759 -> 0.6374; ROC-AUC 0.9979 -> 0.6618 | Supports H5; ISOT score is only a baseline |
| 13 | On WELFake the model is close to trivial baselines | Majority-class accuracy 0.5597 (Real is 55.97% of the external set); an "always Fake" predictor would score F1 0.611 vs the model's 0.637 | Always report baselines next to cross-dataset scores |
| 14 | The model calls unfamiliar real news Fake | Recall Real 0.3323 vs recall Fake 0.8649; 8,963 of 13,423 real articles predicted Fake; precision (Fake) 0.5047 | Examples suggest the model treats opinion/entertainment/culture articles as Fake (see rows 17-18) |
| 15 | Accuracy falls as articles get longer | 0.680 (shortest quarter) to 0.504 (longest quarter) | Check in the error analysis |
| 16 | The (Reuters)-tag subgroup is not informative | Only 19 articles with the tag remain in the external set | Do not report this subgroup |
| 17 | The most confident false "Fake" calls are opinion, entertainment and culture pieces | Real articles predicted Fake with score > 0.999: "FULL TEXT: MILO on why the Democrats Lost...", "Alex Jones Leaks Megyn Kelly's Interview Pitch...", "Tucker Carlson: Kathy Griffin...", "Fran Lebowitz: By the Book", "Living in Andy Cohen's America" (examples from the 6 highest-scoring errors) In the random audit, only 36% of real articles called Fake were opinion/culture; 60% were ordinary political news. | Hypothesis (not yet proven): the model learned "wire-news style = Real", because ISOT Real is only Reuters political/world news |
| 18 | Many confident "missed Fake" cases read like ordinary news-wire headlines | Fake articles predicted Real with score < 0.03: "Japan approves already dead TPP deal", "Iran's Zarif to hold talks with Russia's Lavrov", "Philippine President Duterte wants US troops out" (titles only; titles and the first 400 characters (see the Error audit section)) | Suggests source-level label noise in WELFake; audit a random sample (see the Error audit section) |
| 19 | The failure is not a threshold problem | ROC-AUC 0.6618 (ISOT 0.9979); mean predicted P(Fake) 0.686 vs. true Fake share 0.44; best diagnostic threshold stays 0.5 | Changing the threshold cannot fix it |
---

## Error audit (50 random errors of the ISOT-only model on the WELFake external set)

Notebook 04. Files: `data/processed/error_audit_sample.csv` (not in Git) and `docs/error_audit_labelled.csv`.
Method: 25 real articles predicted Fake and 25 fake articles predicted Real, sampled at random (seed 42). The labels are draft labels produced by an AI assistant from the title and the first 400 characters of each article, then reviewed by a group member (20 of 50 rows reviewed). One annotator; no inter-annotator agreement.

| Category | Real called Fake | Fake called Real | Total |
|---|---|---|---|
| ordinary news | 15 | 12 | 27 |
| opinion/culture | 9 | 5 | 14 |
| satire/clickbait | 0 | 4 | 4 |
| other | 1 | 3 | 4 |
| label looks wrong | 0 | 1 | 1 |
| Total | 25 | 25 | 50 |

Findings:
- Of the 25 real articles called Fake, 9 (36%) are opinion/culture/lifestyle pieces, but 15 (60%) are ordinary political news, many in a partisan-media style.
- Of the 25 fake-labelled articles called Real, 12 read like ordinary news reports (state-media or alternative-outlet style), 5 are commentary, 4 are sensational or satirical, and 3 are other (scraped text, non-English, fragments).
- Only 1 of 50 errors looked like a clearly wrong label.

##  Stage 4: four models, mixed training, cross-dataset comparison (notebook 05)

**Data:** ISOT train 30,838, ISOT test 7,710, WELFake train 14,389, WELFake held-out test 9,593

| Model | Train data | ISOT test F1 | ISOT test acc | WELFake test F1 | WELFake test acc | WELFake test AUC |
|---|---|---|---|---|---|---|
| Linear SVM | A: ISOT only | 0.9870 | 0.9883 | 0.6412 | 0.5618 | 0.6801 |
| Linear SVM | B: WELFake only | 0.6449 | 0.7259 | 0.9554 | 0.9606 | 0.9927 |
| Linear SVM | C: ISOT + WELFake | 0.9671 | 0.9711 | 0.9163 | 0.9227 | 0.9791 |
| Logistic Regression | A: ISOT only | 0.9834 | 0.9851 | 0.6465 | 0.5705 | 0.6908 |
| Logistic Regression | B: WELFake only | 0.6353 | 0.7226 | 0.9536 | 0.9590 | 0.9918 |
| Logistic Regression | C: ISOT + WELFake | 0.9651 | 0.9694 | 0.9147 | 0.9212 | 0.9776 |
| Multinomial NB | A: ISOT only | 0.9499 | 0.9547 | 0.6004 | 0.5308 | 0.5702 |
| Multinomial NB | B: WELFake only | 0.3991 | 0.6363 | 0.9115 | 0.9263 | 0.9860 |
| Multinomial NB | C: ISOT + WELFake | 0.9464 | 0.9533 | 0.7833 | 0.7855 | 0.8841 |
| Random Forest | A: ISOT only | 0.9392 | 0.9467 | 0.6240 | 0.5792 | 0.6588 |
| Random Forest | B: WELFake only | 0.5415 | 0.6800 | 0.9037 | 0.9176 | 0.9753 |
| Random Forest | C: ISOT + WELFake | 0.9242 | 0.9354 | 0.8273 | 0.8380 | 0.9218 |

| Model | Best hyperparameters (GridSearchCV, 5-fold, mixed train) | CV F1 (mean +/- std) |
|---|---|---|
| Logistic Regression | {"C": 10} | 0.9514 +/- 0.0020 |
| Multinomial NB | {"alpha": 0.01} | 0.8913 +/- 0.0036 |
| Linear SVM | {"C": 1} | 0.9532 +/- 0.0015 |
| Random Forest | {"max_depth": 20, "n_estimators": 300} | 0.8942 +/- 0.0021 |

| Baseline | accuracy 'always Real' | accuracy 'always Fake' | F1 'always Fake' |
|---|---|---|---|
| ISOT test | 0.5497 | 0.4503 | 0.621 |
| WELFake held-out test | 0.5597 | 0.4403 | 0.6114 |

SVD (200 components) explained variance on the mixed training set: 0.119


### Findings

| # | Finding | Evidence | Decision |
|---|---|---|---|
| 20 | Models do not generalise across datasets, in both directions | Linear SVM: trained on ISOT -> ISOT F1 0.9870, WELFake F1 0.6412; trained on WELFake -> WELFake F1 0.9554, ISOT F1 0.6449 (accuracy 0.7259) | Each dataset teaches its own source patterns |
| 21 | Mixed training recovers most of the loss | WELFake F1 gain of C over A: SVM +0.2751, LR +0.2682, RF +0.2033, NB +0.1829; ISOT F1 change: SVM -0.0199, LR -0.0183, RF -0.0150, NB -0.0035 | Use mixed training for the final model |
| 22 | The gain does not prove generalisation to new sources | WELFake test articles come from the same mix the model trained on (60% of WELFake) | A third, unseen test set (Pakistani / live news) is needed |
| 23 | Linear SVM and Logistic Regression are best by CV | CV F1 0.9532 +/- 0.0015 (SVM), 0.9514 +/- 0.0020 (LR); NB 0.8913, RF 0.8942 | Difference between SVM and LR is small; run a paired test before choosing |
| 24 | The Random Forest comparison is confounded by dimensionality reduction | RF used 200 SVD components that explain only 11.9% of TF-IDF variance; other models used the full matrix | Run LR/SVM on the same SVD features (ablation) |
| 25 | ISOT-only Naive Bayes is worse than trivial baselines on WELFake | Accuracy 0.5308 vs majority 0.5597; F1 0.6004 vs always-Fake 0.6114 | Report baselines next to every cross-dataset score |
| 26 | Best hyperparameters lie at the edge of two grids | LR C=10 (grid 0.1, 1, 10); NB alpha=0.01 (smallest in grid) | State as a limitation, or extend the grids |
| 27 | WELFake's Fake label is mostly source-level | In the random audit, 12 of 25 fake-labelled articles that the model called Real read as ordinary news reports (state-media or alternative-outlet style); only 1 of 50 errors looked like a wrong label | Content alone cannot separate these cases; treat WELFake labels as source labels |

## Later stages
- Stage 5: statistical comparison of models, SVD ablation, error analysis (notebook 06)
- Stage 6: Pakistani dataset (team member, see task brief), GDELT live news, Google Fact Check API in the verdict
- Stage 7: hypothesis tests (IDS), live evidence layer, Tableau dashboard