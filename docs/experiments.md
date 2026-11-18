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
| 5 | Strong style differences | Mean headline length: Fake 14.3 words, Real 10.0 words; mean exclamation marks per article: Fake 0.745, Real 0.062; mean article length: Fake 427 words, Real 381 words | Keep as real patterns, but remember they may reflect the source, not truthfulness |
| 6 | Reporting words dominate Real | "said" and "told" are top Real words; "image" and "twitter" appear among top Fake words | Check again in the model coefficients (Stage 2) |

### Run 2 (updated notebook with extra source-clue removal)

| Item | Value |
|---|---|
| Rows loaded (Fake + True) | 44,898 (Fake 23,481, Real 21,417) |
| Rows removed: empty text | 631 |
| Rows removed: fewer than 5 words after cleaning | 143 |
| Texts with a `(Reuters)` prefix (Real / Fake) | 21,158 / 2 |
| Texts mentioning "21st Century Wire" (Real / Fake) | 0 / 1,232 |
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
21st Century Wire          0  1232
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
| Texts changed by source-clue removal | 67,749 |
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
| 11 | WELFake label coding is reversed on its documentation page | Page says 0 = fake, but label 1 has 37,106 rows (the fake count in the paper); (Reuters) tag in 60.5% of label 0 vs 0.0% of label 1; labels agree with ISOT on shared articles | Keep 1 = Fake, 0 = Real; no flipping needed |
| 12 | The ISOT-trained model does not generalise to WELFake | Accuracy 0.9786 -> 0.5668 (drop 0.4118, 95% CI 0.4045 to 0.4184); F1 0.9759 -> 0.6374; ROC-AUC 0.9979 -> 0.6618 | Supports H5; ISOT score is only a baseline |
| 13 | On WELFake the model is close to trivial baselines | Majority-class accuracy 0.5597 (Real is 55.97% of the external set); an "always Fake" predictor would score F1 0.611 vs the model's 0.637 | Always report baselines next to cross-dataset scores |
| 14 | The model calls unfamiliar real news Fake | Recall Real 0.3323 vs recall Fake 0.8649; 8,963 of 13,423 real articles predicted Fake; precision (Fake) 0.5047 | Possible cause: the model learned news-agency style as "Real" (to be checked in the error analysis) |
| 15 | Accuracy falls as articles get longer | 0.680 (shortest quarter) to 0.504 (longest quarter) | Check in the error analysis |
| 16 | The (Reuters)-tag subgroup is not informative | Only 19 articles with the tag remain in the external set | Do not report this subgroup |

---

## Later stages (placeholders)
- Stage 4: Pakistani dataset, GDELT live news, Google Fact Check API
- Stage 5: four models, GridSearchCV, cross-dataset evaluation
- Stage 6: hypothesis tests (IDS), live evidence layer, Tableau dashboard
