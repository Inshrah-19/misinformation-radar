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
| 24 | The Random Forest comparison is confounded by dimensionality reduction | RF used 200 SVD components that explain only 11.9% of TF-IDF variance; other models used the full matrix | Superseded by row 32: Random Forest is weaker even on the same SVD features. |
| 25 | ISOT-only Naive Bayes is worse than trivial baselines on WELFake | Accuracy 0.5308 vs majority 0.5597; F1 0.6004 vs always-Fake 0.6114 | Report baselines next to every cross-dataset score |
| 26 | Best hyperparameters lie at the edge of two grids | LR C=10 (grid 0.1, 1, 10); NB alpha=0.01 (smallest in grid) | State as a limitation, or extend the grids |
| 27 | WELFake's Fake label is mostly source-level | In the random audit, 12 of 25 fake-labelled articles that the model called Real read as ordinary news reports (state-media or alternative-outlet style); only 1 of 50 errors looked like a wrong label | Content alone cannot separate these cases; treat WELFake labels as source labels |


## Stage 5: statistical comparison of models, SVD ablation, error analysis (notebook 06)
### McNemar tests (mixed training, config C)

| test set | model A | model B | A right, B wrong | A wrong, B right | p (exact) | better | p (Holm) | significant (0.05) |
|---|---|---|---|---|---|---|---|---|
| ISOT test | Logistic Regression | Multinomial NB | 233 | 109 | 0.0000 | Logistic Regression | 0.0000 | True |
| ISOT test | Logistic Regression | Linear SVM | 21 | 34 | 0.1048 | Linear SVM | 0.1048 | False |
| ISOT test | Logistic Regression | Random Forest | 342 | 80 | 0.0000 | Logistic Regression | 0.0000 | True |
| ISOT test | Multinomial NB | Linear SVM | 107 | 244 | 0.0000 | Linear SVM | 0.0000 | True |
| ISOT test | Multinomial NB | Random Forest | 235 | 97 | 0.0000 | Multinomial NB | 0.0000 | True |
| ISOT test | Linear SVM | Random Forest | 359 | 84 | 0.0000 | Linear SVM | 0.0000 | True |
| WELFake held-out test | Logistic Regression | Multinomial NB | 1512 | 210 | 0.0000 | Logistic Regression | 0.0000 | True |
| WELFake held-out test | Logistic Regression | Linear SVM | 83 | 97 | 0.3326 | Linear SVM | 0.3326 | False |
| WELFake held-out test | Logistic Regression | Random Forest | 1035 | 237 | 0.0000 | Logistic Regression | 0.0000 | True |
| WELFake held-out test | Multinomial NB | Linear SVM | 204 | 1520 | 0.0000 | Linear SVM | 0.0000 | True |
| WELFake held-out test | Multinomial NB | Random Forest | 534 | 1038 | 0.0000 | Random Forest | 0.0000 | True |
| WELFake held-out test | Linear SVM | Random Forest | 1056 | 244 | 0.0000 | Linear SVM | 0.0000 | True |

### Paired bootstrap, F1 difference A-B (95% CI)

| test set | A | B | F1 A | F1 B | diff A-B | ci_low | ci_high | CI excludes 0 |
|---|---|---|---|---|---|---|---|---|
| ISOT test | Logistic Regression | Multinomial NB | 0.9651 | 0.9464 | 0.0187 | 0.0135 | 0.0242 | True |
| ISOT test | Logistic Regression | Linear SVM | 0.9651 | 0.9671 | -0.0020 | -0.0041 | 0.0002 | False |
| ISOT test | Logistic Regression | Random Forest | 0.9651 | 0.9242 | 0.0409 | 0.0342 | 0.0472 | True |
| ISOT test | Multinomial NB | Linear SVM | 0.9464 | 0.9671 | -0.0207 | -0.0261 | -0.0152 | True |
| ISOT test | Multinomial NB | Random Forest | 0.9464 | 0.9242 | 0.0222 | 0.0162 | 0.0279 | True |
| ISOT test | Linear SVM | Random Forest | 0.9671 | 0.9242 | 0.0429 | 0.0360 | 0.0498 | True |
| WELFake held-out test | Logistic Regression | Multinomial NB | 0.9147 | 0.7833 | 0.1314 | 0.1222 | 0.1395 | True |
| WELFake held-out test | Logistic Regression | Linear SVM | 0.9147 | 0.9163 | -0.0017 | -0.0047 | 0.0012 | False |
| WELFake held-out test | Logistic Regression | Random Forest | 0.9147 | 0.8273 | 0.0874 | 0.0793 | 0.0947 | True |
| WELFake held-out test | Multinomial NB | Linear SVM | 0.7833 | 0.9163 | -0.1331 | -0.1411 | -0.1241 | True |
| WELFake held-out test | Multinomial NB | Random Forest | 0.7833 | 0.8273 | -0.0440 | -0.0516 | -0.0365 | True |
| WELFake held-out test | Linear SVM | Random Forest | 0.9163 | 0.8273 | 0.0891 | 0.0812 | 0.0965 | True |

### Repeated 5x3 CV on the mixed training set (F1, mean +/- std)

| model | mean | std |
|---|---|---|
| Logistic Regression | 0.9505 | 0.0029 |
| Multinomial NB | 0.8918 | 0.0035 |
| Linear SVM | 0.9532 | 0.0027 |
| Random Forest | 0.8934 | 0.0029 |

### Pairwise tests on the 15 CV scores

| A | B | mean diff (A-B) | corrected t | p (corrected t) | p (Wilcoxon, 15 scores) | p Holm (corrected t) | p Holm (Wilcoxon) | significant (corrected t) |
|---|---|---|---|---|---|---|---|---|
| Logistic Regression | Multinomial NB | 0.0587 | 31.8790 | 0.0000 | 0.0001 | 0.0000 | 0.0004 | True |
| Logistic Regression | Linear SVM | -0.0027 | -2.8801 | 0.0121 | 0.0003 | 0.0242 | 0.0006 | True |
| Logistic Regression | Random Forest | 0.0572 | 31.5108 | 0.0000 | 0.0001 | 0.0000 | 0.0004 | True |
| Multinomial NB | Linear SVM | -0.0614 | -37.1191 | 0.0000 | 0.0001 | 0.0000 | 0.0004 | True |
| Multinomial NB | Random Forest | -0.0015 | -0.7725 | 0.4526 | 0.1354 | 0.4526 | 0.1354 | False |
| Linear SVM | Random Forest | 0.0599 | 31.7772 | 0.0000 | 0.0001 | 0.0000 | 0.0004 | True |

### SVD ablation (F1)

| model | features | ISOT test | WELFake held-out test |
|---|---|---|---|
| Linear SVM | SVD 100 | 0.9404 | 0.8495 |
| Linear SVM | SVD 200 | 0.9447 | 0.8715 |
| Linear SVM | SVD 300 | 0.9489 | 0.8806 |
| Linear SVM | SVD 50 | 0.9169 | 0.7928 |
| Linear SVM | full TF-IDF (100,000) | 0.9671 | 0.9163 |
| Logistic Regression | SVD 100 | 0.9402 | 0.8471 |
| Logistic Regression | SVD 200 | 0.9450 | 0.8702 |
| Logistic Regression | SVD 300 | 0.9478 | 0.8784 |
| Logistic Regression | SVD 50 | 0.9169 | 0.7948 |
| Logistic Regression | full TF-IDF (100,000) | 0.9651 | 0.9147 |
| Random Forest | SVD 200 | 0.9235 | 0.8274 |
| Random Forest | SVD 50 | 0.9225 | 0.8166 |

SVD explained variance: 50 comps = 0.060, 100 comps = 0.086, 200 comps = 0.120, 300 comps = 0.145

### ISOT-only vs. mixed Logistic Regression weights

Spearman correlation of weights on 81,404 shared terms: 0.565. Strongest 1% ISOT-only terms that change sign in the mixed model: 72 of 815.

| ISOT-only -> FAKE | ISOT-only -> REAL | mixed -> FAKE | mixed -> REAL |
|---|---|---|---|
| video | said | video | said |
| just | president donald | read | president donald |
| gop | wednesday | october | twitter |
| read | tuesday | breaking | follow |
| watch | thursday | just | thursday |
| america | friday | watch | tuesday |
| obama | monday | hillary | friday |
| like | republican | 2016 | wednesday |
| president trump | nov | november | monday |
| president obama | said statement | obama | said statement |
| hillary | minister | anti | https |
| fact | spokesman | today | ms |
| breaking | president barack | photo | pic twitter |
| mr | told | source | follow twitter |
| rep | presidential | november 2016 | sunday |

### Remaining errors, mixed Linear SVM on the WELFake held-out test set

| group | n | accuracy | recall Fake | recall Real |
|---|---|---|---|---|
| ALL | 9593 | 0.9227 | 0.9621 | 0.8916 |
| true class: Real | 5369 | 0.8916 | 0.0000 | 0.8916 |
| true class: Fake | 4224 | 0.9621 | 0.9621 | 0.0000 |
| length: shortest 25% | 2399 | 0.9266 | 0.9710 | 0.8280 |
| length: short-mid | 2404 | 0.9093 | 0.9523 | 0.8736 |
| length: long-mid | 2394 | 0.9039 | 0.9621 | 0.8766 |
| length: longest 25% | 2396 | 0.9508 | 0.9565 | 0.9483 |

### Findings

| # | Finding | Evidence | Decision |
|---|---|---|---|
| 28 | Logistic Regression and Linear SVM are statistically tied on the held-out test sets | McNemar (Holm): ISOT p = 0.105, WELFake p = 0.333; F1 difference LR - SVM: -0.0020 (95% CI -0.0041 to 0.0002) and -0.0017 (-0.0047 to 0.0012) | Treat as equal on test data |
| 29 | Linear SVM is slightly but significantly better in repeated CV | 5x3 CV F1: SVM 0.9532 +/- 0.0027 vs LR 0.9505 +/- 0.0029; difference 0.0027; corrected t p (Holm) = 0.024; Wilcoxon p (Holm) = 0.0006 | Effect is tiny (0.3 F1 points); do not claim SVM "wins" |
| 30 | Naive Bayes and Random Forest are significantly worse than LR and SVM | McNemar p < 0.0001 for all four pairs on both test sets; F1 LR - NB: +0.019 (ISOT), +0.131 (WELFake); LR - RF: +0.041 (ISOT), +0.087 (WELFake); CV p (Holm) < 0.0001 | Not final-model candidates |
| 31 | NB and RF cannot be ranked | ISOT: NB better (+0.022); WELFake: RF better (+0.044); CV corrected t p = 0.45 | No ranking between NB and RF |
| 32 | Random Forest is weaker even on the same SVD features | On 200 SVD components: ISOT F1 LR 0.9450, SVM 0.9447, RF 0.9235; WELFake LR 0.8702, SVM 0.8715, RF 0.8274 | Corrects row 24: RF is genuinely weaker here |
| 33 | SVD loses information | LR F1 rises from 0.917 (50 comps) to 0.948 (300) on ISOT and from 0.795 to 0.878 on WELFake, never reaching full TF-IDF (0.965 and 0.915); 300 components explain 14.5% of variance | Use full TF-IDF for the final model; SVD only for ablation/visualisation |
| 34 | Mixed model weights include collection-period words and Twitter/follow terms | Toward FAKE: october, november, 2016, november 2016; toward REAL: twitter, follow, https, pic twitter, follow twitter, ms, weekday names | Hypothesis: collection-period and source-boilerplate leakage; check frequencies per class. Notebook 07 (rows 38-39): removing these words lowers F1 by about 0.01 only; see row 38. |
| 35 | Mixed training changes what the model uses | Spearman correlation of ISOT-only and mixed LR weights 0.565 (81,404 shared terms); 72 of the 815 strongest ISOT-only terms change sign | Mixed training is not just a larger version of the ISOT model |
| 36 | Fake articles in WELFake external mention the collection period much more often than Real ones | Share of articles containing the word: "2016" Fake 48.3% vs Real 17.8%; "october" 22.9% vs 6.2%; "november" 22.3% vs 10.0% (substring match) | Same kind of shortcut as the `date` column in ISOT; tested in notebook 07. Notebook 07 (rows 38-39): removing these words lowers F1 by about 0.01 only; see row 38. |
| 37 | Real articles mention Twitter/follow/https more often | "twitter" Real 29.2% vs Fake 10.1%; "follow" 39.6% vs 25.9%; "https" 2.2% vs 0.1% (substring match; "follow" also matches "following") | Probable source boilerplate (hypothesis); tested in notebook 07. Notebook 07 (rows 38-39): removing these words lowers F1 by about 0.01 only; see row 38. |
| 38 | The gain of mixed training survives removal of date and boilerplate words | Gain of C over A on WELFake (F1): Linear SVM +0.2751 (none), +0.2722 (dates), +0.2681 (dates + boilerplate); Logistic Regression +0.2681, +0.2649, +0.2583. Removing the words lowered the mixed model's WELFake F1 by only 0.010-0.012 (SVM 0.9163 -> 0.9064; LR 0.9147 -> 0.9023); the ISOT-only model barely changed (0.6412 -> 0.6383) | The gain is not explained by dates and boilerplate; it does not prove the model learned truthfulness, because other words still identify the source |
| 39 | Outlet and author names remain among the strongest features | After removing dates and boilerplate: toward FAKE "21wire", "getty", "photo", "source"; toward REAL "breitbart", "milo", "pam key", "ms", "percent", weekday names | Tested in notebook 07 (rows 38 and 41): the gain is robust; no full re-clean needed. |
| 40 | WELFake texts contain truncated URLs that our regex misses | Remnants such as "https: ." and "pic. " appear in real articles (e.g. "#AMJoy https: .", "https: . - Ted Cruz (@tedcruz)"); the dataset's own preprocessing cut the URLs | Add the pattern `https?:\s*\.?` and `pic\.\s` to the cleaning rules if the cleaning is re-run |
| 41 | The gain of mixed training survives removal of dates, boilerplate and outlet names | Gain of C over A on WELFake (F1): Linear SVM +0.2751 (none) -> +0.2636 (dates + boilerplate + sources); Logistic Regression +0.2681 -> +0.2547. Mixed-model WELFake F1: SVM 0.9163 -> 0.9037, LR 0.9147 -> 0.9001. ISOT-only model: 0.6412 -> 0.6401 | The gain is robust to these word groups; it shows that the model can learn WELFake's own style, not that it works on new sources |
| 42 | Source identifiers keep reappearing after word removal | After removing the listed outlet names, new identifiers appear among the strongest Real words ("pamkeynen", "key pamkeynen"); top words are reporting style ("said", "said statement", weekday names) and clickbait/format words ("video", "watch", "read", "breaking", "photo", "source") | Word-list removal cannot remove all source signal; rely on external test sets (Pakistani, live news) |

## Stage 6 - IDS hypothesis tests H1-H3 (notebook 08)
### H1 and H2: Mann-Whitney U tests (Fake vs Real; positive r = Fake larger)

| hypothesis | dataset | feature | median Real | median Fake | rank-biserial r | size | p (Holm) | Fake higher? |
|---|---|---|---|---|---|---|---|---|
| H1 | ISOT | Sentiment of text (VADER) | 0.2263 | -0.3542 | -0.09428 | negligible | 1.659e-56 | no |
| H1 | ISOT | Sentiment of title (VADER) | 0 | -0.128 | -0.143 | negligible | 1.329e-131 | no |
| H2 | ISOT | Exclamation marks per 1,000 chars | 0 | 0 | 0.2882 | small | 0 | yes |
| H2 | ISOT | Share of ALL-CAPS words | 0.001299 | 0.00678 | 0.3005 | small | 0 | yes |
| H2 | ISOT | Question marks per 1,000 chars | 0 | 0 | 0.4343 | medium | 0 | yes |
| -- | ISOT | Article length (words) | 355 | 373 | 0.08922 | negligible | 7.058e-51 | yes |
| -- | ISOT | Title length (words) | 10 | 14 | 0.7414 | large | 0 | yes |
| H1 | WELFake (not in ISOT) | Sentiment of text (VADER) | 0.6229 | 0 | -0.09445 | negligible | 8.552e-36 | no |
| H1 | WELFake (not in ISOT) | Sentiment of title (VADER) | 0 | 0 | -0.01753 | negligible | 0.01583 | no |
| H2 | WELFake (not in ISOT) | Exclamation marks per 1,000 chars | 0 | 0 | 0.1514 | small | 2.479e-176 | yes |
| H2 | WELFake (not in ISOT) | Share of ALL-CAPS words | 0.00241 | 0.006452 | 0.2446 | small | 4.733e-236 | yes |
| H2 | WELFake (not in ISOT) | Question marks per 1,000 chars | 0 | 0 | 0.1044 | negligible | 3.57e-53 | yes |
| -- | WELFake (not in ISOT) | Article length (words) | 782 | 399 | -0.3478 | medium | 0 | no |
| -- | WELFake (not in ISOT) | Title length (words) | 10 | 10 | 0.04166 | negligible | 4.974e-08 | yes |

### Direction agreement between the two datasets

| hypothesis | feature | ISOT | WELFake (not in ISOT) | same direction |
|---|---|---|---|---|
| -- | Article length (words) | 0.08922 | -0.3478 | False |
| -- | Title length (words) | 0.7414 | 0.04166 | True |
| H1 | Sentiment of text (VADER) | -0.09428 | -0.09445 | True |
| H1 | Sentiment of title (VADER) | -0.143 | -0.01753 | True |
| H2 | Exclamation marks per 1,000 chars | 0.2882 | 0.1514 | True |
| H2 | Question marks per 1,000 chars | 0.4343 | 0.1044 | True |
| H2 | Share of ALL-CAPS words | 0.3005 | 0.2446 | True |

### H3: association with dataset artefacts

| test | chi2 | dof | p | Cramer's V | reading |
|---|---|---|---|---|---|
| ISOT: subject x label | 3.855e+04 | 6 | 0 | 1 | artefact almost determines the label |
| ISOT: (Reuters) tag x label | 3.765e+04 | 1 | 0 | 0.9882 | artefact almost determines the label |
| WELFake (not in ISOT): (Reuters) tag x label | 10.07 | 1 | 0.001503 | 0.0205 | weak |

(articles per dataset and class: ISOT / Fake: 17,359; ISOT / Real: 21,189; WELFake (not in ISOT) / Fake: 10,559; WELFake (not in ISOT) / Real: 13,423)



| # | Finding | Evidence | Decision |
|---|---|---|---|
| 43 | H1 (sentiment): not supported in practice | VADER compound, Mann-Whitney U, Holm-corrected p < 0.05 in both datasets, but rank-biserial r = -0.094 (ISOT) and -0.094 (WELFake) for text; -0.143 and -0.018 for titles; Fake slightly more negative | Statistically detectable, practically negligible |
| 44 | H2 (sensational wording): supported in both datasets, small effects | Fake higher in exclamation marks (r = 0.288 ISOT, 0.151 WELFake), share of ALL-CAPS words (0.301, 0.245), question marks (0.434 medium, 0.104 negligible); same direction in both datasets | Weak to medium signal; report effect sizes, not p-values |
| 45 | Title length difference is a dataset artefact | ISOT: Fake titles 14 vs Real 10 words (r = 0.741, large); WELFake: 10 vs 10 (r = 0.042) | Source style, not fake vs real in general |
| 46 | Article length differs in direction between datasets | ISOT: Fake longer (r = 0.089, negligible); WELFake: Fake shorter (median 399 vs 782 words, r = -0.348, medium) | Length is not a stable signal |
| 47 | H3: subject and the Reuters tag almost determine the label in ISOT | Cramer's V = 1.00 (subject) and 0.988 (Reuters tag); WELFake external: V = 0.021 | ISOT accuracy is not a reliable quality measure |

## Stage 7 - Pakistani external test set (notebook 09)

(RSS + Google Fact Check Tools API): 1,719 rows (Real 809 from Dawn, Express Tribune, The Nation, ARY News, APP; Fake 910 fact-checked claims). Fake claims: about two thirds from Indian fact-checkers (607 of 910), 248 from AFP Fact Check, 41 from Soch Fact Check.


### Subsets

| subset | Real | Fake | median words Real | median words Fake |
|---|---|---|---|---|
| all | 809 | 910 | 29.0 | 13.0 |
| non-media claims | 809 | 395 | 29.0 | 13.0 |
| real with summary vs non-media claims | 699 | 395 | 33.0 | 13.0 |
| length-matched | 425 | 425 | 13.0 | 13.0 |
| length-matched + non-media | 372 | 372 | 13.0 | 13.0 |
| title only | 809 | 910 | 29.0 | 13.0 |

### Trivial baselines

| subset | baseline | n | accuracy | F1 (Fake) | precision | recall Fake | specificity (Real) | ROC-AUC |
|---|---|---|---|---|---|---|---|---|
| all | always Real | 1719 | 0.471 | 0.000 | 0.000 | 0.000 | 1.000 | 0.500 |
| all | length only (CV) | 1719 | 0.713 | 0.755 | 0.690 | 0.833 | 0.578 | 0.743 |
| all | keyword rule: media words -> Fake | 1719 | 0.758 | 0.712 | 0.961 | 0.566 | 0.974 | 0.770 |
| non-media claims | always Real | 1204 | 0.672 | 0.000 | 0.000 | 0.000 | 1.000 | 0.500 |
| non-media claims | length only (CV) | 1204 | 0.672 | 0.411 | 0.500 | 0.349 | 0.829 | 0.739 |
| non-media claims | keyword rule: media words -> Fake | 1204 | 0.654 | 0.000 | 0.000 | 0.000 | 0.974 | 0.487 |
| real with summary vs non-media claims | always Real | 1094 | 0.639 | 0.000 | 0.000 | 0.000 | 1.000 | 0.500 |
| real with summary vs non-media claims | length only (CV) | 1094 | 0.717 | 0.605 | 0.609 | 0.600 | 0.783 | 0.807 |
| real with summary vs non-media claims | keyword rule: media words -> Fake | 1094 | 0.620 | 0.000 | 0.000 | 0.000 | 0.970 | 0.485 |
| length-matched | always Real | 850 | 0.500 | 0.000 | 0.000 | 0.000 | 1.000 | 0.500 |
| length-matched | length only (CV) | 850 | 0.500 | 0.544 | 0.500 | 0.598 | 0.402 | 0.491 |
| length-matched | keyword rule: media words -> Fake | 850 | 0.772 | 0.708 | 0.983 | 0.553 | 0.991 | 0.772 |
| length-matched + non-media | always Real | 744 | 0.500 | 0.000 | 0.000 | 0.000 | 1.000 | 0.500 |
| length-matched + non-media | length only (CV) | 744 | 0.492 | 0.468 | 0.491 | 0.446 | 0.538 | 0.473 |
| length-matched + non-media | keyword rule: media words -> Fake | 744 | 0.496 | 0.000 | 0.000 | 0.000 | 0.992 | 0.496 |
| title only | always Real | 1719 | 0.471 | 0.000 | 0.000 | 0.000 | 1.000 | 0.500 |
| title only | length only (CV) | 1719 | 0.713 | 0.755 | 0.690 | 0.833 | 0.578 | 0.743 |
| title only | keyword rule: media words -> Fake | 1719 | 0.758 | 0.712 | 0.961 | 0.566 | 0.974 | 0.770 |

### Models (not retrained)

| subset | model | n | accuracy | F1 (Fake) | recall Fake | specificity (Real) | ROC-AUC |
|---|---|---|---|---|---|---|---|
| all | ISOT-only LR | 1719 | 0.739 | 0.741 | 0.703 | 0.780 | 0.839 |
| all | Mixed LR | 1719 | 0.702 | 0.773 | 0.960 | 0.412 | 0.861 |
| all | Mixed SVM | 1719 | 0.694 | 0.762 | 0.926 | 0.433 | 0.840 |
| all | Mixed NB | 1719 | 0.616 | 0.484 | 0.341 | 0.926 | 0.774 |
| all | Mixed RF | 1719 | 0.695 | 0.752 | 0.871 | 0.497 | 0.760 |
| non-media claims | ISOT-only LR | 1204 | 0.666 | 0.460 | 0.433 | 0.780 | 0.705 |
| non-media claims | Mixed LR | 1204 | 0.580 | 0.591 | 0.924 | 0.412 | 0.743 |
| non-media claims | Mixed SVM | 1204 | 0.573 | 0.570 | 0.861 | 0.433 | 0.711 |
| non-media claims | Mixed NB | 1204 | 0.678 | 0.257 | 0.170 | 0.926 | 0.684 |
| non-media claims | Mixed RF | 1204 | 0.599 | 0.569 | 0.808 | 0.497 | 0.670 |
| real with summary vs non-media claims | ISOT-only LR | 1094 | 0.678 | 0.493 | 0.433 | 0.817 | 0.743 |
| real with summary vs non-media claims | Mixed LR | 1094 | 0.630 | 0.643 | 0.924 | 0.464 | 0.779 |
| real with summary vs non-media claims | Mixed SVM | 1094 | 0.621 | 0.621 | 0.861 | 0.485 | 0.748 |
| real with summary vs non-media claims | Mixed NB | 1094 | 0.667 | 0.269 | 0.170 | 0.948 | 0.720 |
| real with summary vs non-media claims | Mixed RF | 1094 | 0.654 | 0.627 | 0.808 | 0.567 | 0.723 |
| length-matched | ISOT-only LR | 850 | 0.699 | 0.704 | 0.718 | 0.680 | 0.781 |
| length-matched | Mixed LR | 850 | 0.598 | 0.706 | 0.965 | 0.231 | 0.812 |
| length-matched | Mixed SVM | 850 | 0.592 | 0.695 | 0.929 | 0.254 | 0.783 |
| length-matched | Mixed NB | 850 | 0.631 | 0.505 | 0.376 | 0.885 | 0.695 |
| length-matched | Mixed RF | 850 | 0.579 | 0.673 | 0.868 | 0.289 | 0.649 |
| length-matched + non-media | ISOT-only LR | 744 | 0.551 | 0.491 | 0.433 | 0.669 | 0.586 |
| length-matched + non-media | Mixed LR | 744 | 0.573 | 0.683 | 0.922 | 0.223 | 0.642 |
| length-matched + non-media | Mixed SVM | 744 | 0.555 | 0.658 | 0.858 | 0.253 | 0.600 |
| length-matched + non-media | Mixed NB | 744 | 0.522 | 0.255 | 0.164 | 0.879 | 0.561 |
| length-matched + non-media | Mixed RF | 744 | 0.539 | 0.634 | 0.798 | 0.280 | 0.509 |
| title only | ISOT-only LR | 1719 | 0.644 | 0.674 | 0.695 | 0.587 | 0.728 |
| title only | Mixed LR | 1719 | 0.582 | 0.709 | 0.962 | 0.155 | 0.772 |
| title only | Mixed SVM | 1719 | 0.575 | 0.698 | 0.927 | 0.179 | 0.745 |
| title only | Mixed NB | 1719 | 0.571 | 0.456 | 0.340 | 0.832 | 0.612 |
| title only | Mixed RF | 1719 | 0.532 | 0.663 | 0.871 | 0.150 | 0.543 |

### Bootstrap 95% intervals (subset all)

| model | specificity | spec 95% CI | recall Fake | recall 95% CI |
|---|---|---|---|---|
| ISOT-only LR | 0.780 | 0.752 to 0.806 | 0.703 | 0.673 to 0.732 |
| Mixed LR | 0.412 | 0.380 to 0.446 | 0.960 | 0.947 to 0.972 |
| Mixed SVM | 0.433 | 0.399 to 0.466 | 0.926 | 0.909 to 0.944 |
| Mixed NB | 0.926 | 0.909 to 0.943 | 0.341 | 0.311 to 0.371 |
| Mixed RF | 0.497 | 0.460 to 0.531 | 0.871 | 0.849 to 0.892 |


| # | Finding | Evidence | Decision |
|---|---|---|---|
| 48 | The Pakistani set differs from the training data in length, format, topic and source | Median words: Fake 13, Real 29; title = text in 94.5% of Fake vs 13.6% of Real; "video" in 37.9% of Fake vs 1.9% of Real; "India" 32.9% vs 2.8%; length alone gives AUC 0.743 | Describe it as "fact-checked claims vs. Pakistani headlines"; use trivial baselines and matched subsets |
| 49 | A trivial keyword rule beats every model's accuracy on the full set | Rule "media words -> Fake": accuracy 0.758, F1 0.712, specificity 0.974; best model accuracy 0.739 (ISOT-only LR) | A single accuracy is not meaningful on this set |
| 50 | Mixed training raises false alarms on credible Pakistani headlines | Specificity: ISOT-only LR 0.780 (95% CI 0.752-0.806), Mixed LR 0.412 (0.380-0.446), Mixed SVM 0.433, Mixed RF 0.497; recall of Fake rises from 0.703 to 0.960; title-only specificity of Mixed LR 0.155 | About 59% of credible headlines are flagged Fake by the mixed LR; the ML score alone must not decide |
| 51 | With length and media words controlled, models are close to chance | Length-matched + non-media (372 + 372): AUC Mixed LR 0.642, SVM 0.600, ISOT-only LR 0.586, NB 0.561, RF 0.509; accuracy 0.52-0.57; trivial baselines AUC 0.47-0.50 | No model reliably detects debunked text claims on Pakistani data |
| 52 | Mixed Naive Bayes errs in the opposite direction | Specificity 0.926 but recall 0.341 (0.164 on the hardest subset) | Different bias, not better performance |
| 53 | Mixed training improves ranking but breaks the default threshold on Pakistani data | AUC (all): Mixed LR 0.861 vs ISOT-only 0.839; specificity 0.412 vs 0.780; hardest subset AUC 0.642 vs 0.586 | A threshold would need local validation data; do not tune on the test set |
| 54 | False alarms on Real Pakistani outlets follow text length, not outlet credibility | Median words: ARY 10 (title = text), Express Tribune 13, The Nation 33, APP 41, Dawn 227. False alarm rate ISOT-only LR: 45.5%, 34.1%, 12.6%, 12.8%, 8.7%; Mixed LR: 91.8%, 79.0%, 52.2%, 51.3%, 23.6% | Short, headline-like text is flagged Fake; the model cannot be used on headlines |
| 55 | Recall of Fake claims depends on whether they mention media | ISOT-only LR: 91.1% for claims mentioning video/photo etc. (n = 515) vs 43.3% for other claims (n = 395); Mixed LR: 98.8% vs 92.4% | Mixed LR flags almost every short text; high recall comes with 59% false alarms |
| 56 | Recall by fact-checker group is not meaningful | ISOT-only / Mixed LR recall: Indian outlets 0.735 / 0.970 (n = 607), AFP Fact Check 0.657 / 0.935 (n = 248), Soch Fact Check (Pakistan) 0.561 / 0.951 (n = 41) | Groups differ in claim type and length; do not compare outlets |

## Stage 8 - 
| Item | Value |
|---|---|
| Collection window | 2026-11-20 to 2026-12-19 |
| Sources | rss_live.csv, rss_live_cloud.csv (RSS feeds: Al Jazeera, BBC, Business Recorder, Dawn, Express Tribune, The Guardian) |
| Dropped before analysis | 124 older than 30 days; 1,034 international headlines not about Pakistan |
| Articles after cleaning | 2,197 from 11 outlets (99.8% from Pakistani outlets) |
| Story grouping | cosine similarity >= 0.45, within 48 h; 1,994 stories, 31 with 3+ outlets; Silhouette 0.591 |
| Spread (3+ outlet stories) | median 3 outlets, median 9.5 h between first and last article |
| H4 Kruskal-Wallis (story-centred title sentiment) | 8 outlets, n = 290: H = 8.05, p = 0.328, epsilon-squared = 0.00374 |

| Outlet (top 10) | Articles |
|---|---|
| dawn.com | 612 |
| brecorder.com | 456 |
| nation.com.pk | 327 |
| tribune.com.pk | 236 |
| arynews.tv | 220 |
| dailytimes.com.pk | 140 |
| app.com.pk | 128 |
| geo.tv | 73 |
| aljazeera.com | 3 |
| theguardian.com | 1 |

| # | Finding | Evidence | Decision |
|---|---|---|---|
| 57 | Live headline sample (RSS feeds of Pakistani outlets) | 2,197 headlines from 11 outlets (99.8% Pakistani), 20 Nov - 19 Dec 2026; dropped 124 older than 30 days and 1,034 international headlines not about Pakistan | International comparison impossible (4 non-Pakistani headlines) |
| 58 | Story grouping works for multi-outlet stories | 1,994 stories; 117 with 2+ outlets, 31 with 3+; Silhouette 0.591; manual check of 10 random multi-outlet stories: 10 of 10 were one event (precision 100%, Wilson 95% CI about 72-100%) | Recall not measured; single-article stories may hide missed matches |
| 59 | H4 not supported at the 5% level | Kruskal-Wallis on story-centred title sentiment: 7 outlets, n = 108 articles (31 stories), H = 12.0, p = 0.063, epsilon-squared = 0.059 | Inconclusive: small sample; VADER on headlines is crude |
| 60 | Stories spread within hours | Stories with 3+ outlets: median 3 outlets, median 9.5 h between first and last article | Descriptive only |