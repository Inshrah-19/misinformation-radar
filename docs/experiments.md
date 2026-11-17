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

## Later stages (placeholders)

- Stage 3: WELFake cleaning, overlap with ISOT, first cross-dataset test
- Stage 4: Pakistani dataset, GDELT live news, Google Fact Check API
- Stage 5: four models, GridSearchCV, cross-dataset evaluation
- Stage 6: hypothesis tests (IDS), live evidence layer, Tableau dashboard
