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
