"""Collect headlines from the RSS feeds listed in data/raw/live/feeds_live.csv.

Run from the project folder (with the .venv active):
    python scripts\\collect_live_rss.py                  # one run
    python scripts\\collect_live_rss.py --every-hours 8  # keep running; one run every 8 hours (laptop must stay on)
New headlines are appended to data/raw/live/rss_live.csv; duplicates (same URL) are skipped.
"""
import argparse, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.config import DATA_RAW
from src.live import rss_collect

FEEDS = DATA_RAW / "live" / "feeds_live.csv"
RAW = DATA_RAW / "live" / "rss_live.csv"
DEFAULT = """outlet,section,url,country
Dawn,home,https://www.dawn.com/feeds/home,Pakistan
Dawn,business,https://www.dawn.com/feeds/business,Pakistan
Express Tribune,pakistan,https://tribune.com.pk/pakistan/feed/,Pakistan
Business Recorder,latest,https://www.brecorder.com/feeds/latest-news,Pakistan
BBC,asia,http://feeds.bbci.co.uk/news/world/asia/rss.xml,United Kingdom
BBC,world,http://feeds.bbci.co.uk/news/world/rss.xml,United Kingdom
Al Jazeera,all,https://www.aljazeera.com/xml/rss/all.xml,Qatar
The Guardian,world,https://www.theguardian.com/world/rss,United Kingdom
"""

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--every-hours", type=float, default=0)
    a = ap.parse_args()
    FEEDS.parent.mkdir(parents=True, exist_ok=True)
    if not FEEDS.exists():
        FEEDS.write_text(DEFAULT, encoding="utf-8"); print("Created default feed list:", FEEDS)
    while True:
        rss_collect(FEEDS, RAW)
        if not a.every_hours:
            break
        print(f"Sleeping {a.every_hours} hours (Ctrl+C to stop)..."); time.sleep(a.every_hours * 3600)
