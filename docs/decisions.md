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
| D11 | WELFake external (not in ISOT) is split once into 60% train / 40% held-out test (`welfake_split.csv`, seed 42) | Lets us train on both datasets and still keep a test set that no model has seen |
| D12 | Three training configurations: A ISOT only, B WELFake only, C ISOT + WELFake; both test sets for every model | Measures generalisation in both directions and the benefit of mixed training |
| D13 | Hyperparameters tuned once with GridSearchCV (5-fold stratified, F1) on the mixed training set and reused for A and B | Keeps runtime manageable on laptops and keeps the comparison between configurations fair |
| D14 | TF-IDF (and SVD) fitted on training articles only; CV for tuning runs on the matrix fitted on the full training set | IDF statistics never use labels or test articles; accepted shortcut to keep tuning fast |
| D15 | Random Forest uses SVD-reduced features (200 components); other models use the full TF-IDF matrix | Random Forest is too slow and weak on 100,000 sparse features; this also gives the IDS lab its dimensionality-reduction step |
| D16 | Error audit: 50 random errors (25 real called Fake, 25 fake called Real, seed 42); draft labels by an AI assistant from title + first 400 characters, reviewed by a group member; disclosed in the report | Measures how much of the "model error" is really label noise or source-level labels |
| D17 | Pakistani dataset: Real = credible outlets via RSS (label 0, source-level); Fake = claims rated false by professional fact-checkers via the Google Fact Check Tools API (label 1); rating words and review titles are never put in title/text; text limited to 1,500 characters | Gives a third test set from a different source; avoids leaking the answer through fact-checkers' wording |
| D18 | Model comparison tests: exact McNemar on held-out predictions (main test); paired bootstrap 95% CI for F1 differences; repeated 5x3 CV with the Nadeau-Bengio corrected t-test; all p-values Holm-corrected | An exact Wilcoxon on 5 folds cannot go below p = 0.0625; corrected t accounts for overlapping training sets |
| D19 | SVD ablation: Logistic Regression, Linear SVM and Random Forest on 50/100/200/300 SVD components vs. full TF-IDF; Naive Bayes excluded | NB needs non-negative features; the ablation also makes the Random Forest comparison fair |
| D20 | Final model candidate: Logistic Regression on full TF-IDF, trained on ISOT + WELFake (config C), best C = 10; Linear SVM reported as equivalent on test sets and 0.003 F1 better in repeated CV | LR and SVM are tied on held-out tests; LR gives interpretable word weights and probabilities; NB and RF are significantly worse |
| D21 | The Pakistani dataset is described as "fact-checked claims vs. Pakistani headlines" and evaluated only against trivial baselines (length only, keyword rule) and on length-matched / non-media subsets; models are not retrained on it | Fake and Real differ in length, format, topic and source, so a single accuracy would mostly measure these differences |
| D22 | Verdict logic (revised): "Likely false" requires a fact-check rated false for a similar claim; 3+ independent outlets -> "Corroborated"; an ML flag with no outside evidence is only "Suspicious (unverified)"; the ML score is ignored for texts under 30 words; Gemini explains the evidence and never decides | The Pakistani external test showed 59-85% false alarms on credible headlines, and the live headline sample covers only a few outlets, so "not found" cannot mean fake |
| D23 | H4 uses stories with 3+ outlets and outlets with at least 10 such articles (MIN_OUTLET = 10); stories with 2+ outlets are reported as a sensitivity check | Pre-specified main analysis; the sensitivity check shows whether the conclusion depends on the threshold |