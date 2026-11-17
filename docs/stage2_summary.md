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
