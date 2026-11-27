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
| 34 | Mixed model weights include collection-period words and Twitter/follow terms | Toward FAKE: october, november, 2016, november 2016; toward REAL: twitter, follow, https, pic twitter, follow twitter, ms, weekday names | Hypothesis: collection-period and source-boilerplate leakage; check frequencies per class |
| 35 | Mixed training changes what the model uses | Spearman correlation of ISOT-only and mixed LR weights 0.565 (81,404 shared terms); 72 of the 815 strongest ISOT-only terms change sign | Mixed training is not just a larger version of the ISOT model |

## Later stages
- Stage 6: Pakistani dataset (team member, see task brief), GDELT live news, Google Fact Check API in the verdict
- Stage 7: hypothesis tests (IDS), live evidence layer, Tableau dashboard