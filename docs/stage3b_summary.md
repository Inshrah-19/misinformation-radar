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
