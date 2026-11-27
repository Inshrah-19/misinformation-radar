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
