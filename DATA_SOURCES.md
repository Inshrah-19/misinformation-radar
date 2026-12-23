# Data sources and how to obtain them

Datasets are not stored in the repository or in the submission folder because of their size. All are public.
Fixed random seed 42 is used everywhere; label coding for every dataset: **1 = Fake, 0 = Real**.

| Data | Source | Where to put it | Used in |
|---|---|---|---|
| ISOT Fake News Dataset (Fake.csv, True.csv; 44,898 articles) | University of Victoria ISOT lab: https://onlineacademiccommunity.uvic.ca/isot/datasets/ | `data/raw/isot/` | notebooks 01, 02, 03, 05-10 |
| WELFake (WELFake_Dataset.csv; 72,134 articles) | Kaggle "WELFake dataset" (saurabhshahane/fake-news-classification) or Zenodo record 4561253 | `data/raw/welfake/` | notebooks 03-07, 09 |
| Pakistani external set (1,719 items: Real from Pakistani outlets' RSS feeds, Fake = claims rated false by fact-checkers) | Built by a team member with RSS feeds and the Google Fact Check Tools API (scripts in the Pakistani data kit) | `data/raw/pakistani/pakistani_dataset.csv` | notebook 09 |
| Live headlines (2,197 after cleaning; 20 Nov - 19 Dec 2026) | RSS feeds listed in `config/feeds_live.csv`, collected by `scripts/collect_live_rss.py` (GitHub Actions); stored in the branch `live-data` (file rss_live.csv) | `data/raw/live/rss_live_cloud.csv` | notebook 10, app |
| Fact-checks | Google Fact Check Tools API (free key): https://developers.google.com/fact-check/tools/api | queried live | app, Pakistani set |

## What is included in the submission folder
- `tableau/*.csv` and `reports/*.csv`: summary tables and headline metadata exported by the notebooks (no article text); they are enough to open the Tableau workbook.
- Small samples are in `samples/` if provided.

## Terms of use
Public datasets are used for educational purposes and cited. For live data only headlines, links, outlet names and times are stored, taken from the outlets' public RSS feeds; no full article text and no personal data.
