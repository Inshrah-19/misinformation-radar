# Decisions Log - Misinformation Radar

| # | Decision | Reason |
|---|---|---|
| D1 | Label coding: 1 = Fake (positive class), 0 = Real, for every dataset | Precision/recall are then reported for fake news; avoids mix-ups between datasets |
| D2 | Shared table format: `id, title, text, label, source_dataset, subject, date` (+ `text_raw`) | Lets every dataset use the same code |
| D3 | Random seed 42 everywhere | Reproducible results |
| D4 | Remove duplicates **before** the train/test split | Avoids test articles that also appear in training |
| D5 | Texts with the same content but different labels are removed entirely | They are ambiguous and cannot be learned reliably |
| D6 | Remove source clues from the text (Reuters tag, "21st Century Wire", image credits, URLs, pic.twitter.com) | The model should learn writing patterns, not the name of the source |
| D7 | `subject` and `date` are never used as model features | They separate the classes almost perfectly in ISOT (leakage) |
| D8 | One fixed train/test split saved in `data/processed/isot_split.csv`, reused by every model | Fair comparison on the same test articles |
| D9 | TF-IDF is fitted on training data only | Avoids information leaking from the test set |
| D10 | A high ISOT score is a baseline, not a result; cross-dataset tests are the real result | ISOT is mostly US political news from 2015-2018 with strong source clues |
