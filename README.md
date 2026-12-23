# Misinformation Radar

Hybrid fake-news analysis: classifiers trained on ISOT and WELFake, tested across datasets, combined with live news
corroboration, a fact-check lookup and a Gemini explanation in a Streamlit app.
Course work: Machine Learning Lab (AIL-301) and Introduction to Data Science Lab (CSL-487), Bahria University Karachi, Fall 2026.

Group: Inshrah (02-134241-030), Ayman Khan (02-134241-024), Hafsa Khattak (IDS lab only).

## Folder structure
```
src/          shared code (config, cleaning, evaluation, live news, verdict, fact-check, Gemini)
notebooks/    01-10, run in this order (see below)
app/          Streamlit demo (streamlit_app.py)
scripts/      collect_live_rss.py (RSS headline collector)
config/       feeds_live.csv (RSS feeds used by the collector)
.github/      workflows/collect_rss.yml (scheduled collection)
docs/         experiments.md (every result), decisions.md (every decision), stage summaries
reports/      result tables and figures exported by the notebooks
tableau/      light CSV tables used by the Tableau dashboard (no article text)
```
Not in the repository: `data/` (datasets), `models/` (trained models) and `.env` (API keys). See DATA_SOURCES.md.

## Set-up
```
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
```
Create a file `.env` in the project folder:
```
FACTCHECK_API_KEY=your_google_fact_check_key
GEMINI_API_KEY=your_gemini_key
```
(Both keys are free and optional; the app also runs without them.)

## Run order of the notebooks
| # | Notebook | Purpose | Lab |
|---|---|---|---|
| 01 | data_exploration | ISOT: load, clean, EDA, leakage checks | both |
| 02 | baseline_model | ISOT split, TF-IDF + Logistic Regression | ML |
| 03 | welfake_cleaning_overlap | WELFake cleaning, label check, overlap with ISOT | both |
| 04 | cross_dataset_test | ISOT model on WELFake, bootstrap intervals, error audit sample | both |
| 05 | model_comparison | four models, GridSearchCV, mixed training | both |
| 06 | statistical_comparison_ablation | McNemar, bootstrap, repeated CV, SVD ablation | both |
| 07 | shortcut_robustness | does the gain survive removing date/boilerplate/outlet words | ML |
| 08 | hypothesis_tests_h1_h3 | Mann-Whitney, chi-square; exports for Tableau | IDS |
| 09 | pakistani_external_test | models on the Pakistani set with baselines | both |
| 10 | gdelt_live_news | live headlines, story grouping, H4, exports for Tableau | IDS |

Place the datasets in `data/raw/` first (DATA_SOURCES.md). Notebook 10 reads the headline files in `data/raw/live/`.

## Application
```
python -m streamlit run app/streamlit_app.py
```
Needs `models/stage4_C_Logistic_Regression.joblib` (created by notebook 05) and, for corroboration, headline files in `data/raw/live/`.

## Live headline collection
`.github/workflows/collect_rss.yml` runs `scripts/collect_live_rss.py` four times a day on GitHub Actions and stores the headlines in the branch `live-data`.
To use them locally: `git fetch origin live-data` and `git show origin/live-data:rss_live.csv > data\raw\live\rss_live_cloud.csv`.
