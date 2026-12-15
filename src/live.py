"""Live-news helpers: GDELT DOC API client, story grouping and corroboration.
Used by notebook 10 and (later) by the Streamlit demo."""
import json, re, time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
import numpy as np
import pandas as pd
import requests
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors

GDELT_URL = "https://api.gdeltproject.org/api/v2/doc/doc"
HEADERS = {"User-Agent": "MisinformationRadar-student-project/1.0 (educational use; Bahria University Karachi)"}


class GdeltBlocked(Exception):
    """GDELT is throttling this connection (HTTP 429 or the 'please limit requests' message)."""


def gdelt_query(query, start=None, end=None, maxrecords=250, timespan=None, retries=2, sleep=6, timeout=40, mock=None,
                throttle_waits=(60, 180)):
    """Return a list of article dicts (url, title, seendate, domain, language, sourcecountry ...).
    start/end: 'YYYYMMDDHHMMSS'.  GDELT allows about one request every 5 seconds, so callers must sleep between calls.
    If GDELT throttles us (HTTP 429 / 'please limit requests') we wait much longer before ONE more try and then raise
    GdeltBlocked, so that the caller can stop instead of making the throttling worse."""
    if mock:                                           # offline test mode
        return json.loads(Path(mock).read_text(encoding="utf-8")).get("articles", [])
    params = {"query": query, "mode": "artlist", "format": "json", "maxrecords": maxrecords, "sort": "datedesc"}
    if start and end:
        params["startdatetime"], params["enddatetime"] = start, end
    elif timespan:
        params["timespan"] = timespan
    msg, throttled = "", False
    for attempt in range(retries):
        throttled = False
        try:
            r = requests.get(GDELT_URL, params=params, headers=HEADERS, timeout=timeout)
            if r.status_code == 200:
                try:
                    return r.json().get("articles", [])
                except ValueError:                     # plain-text answer instead of JSON
                    msg = r.text[:120].replace("\n", " ")
                    throttled = "limit requests" in r.text.lower()
            else:
                msg = f"HTTP {r.status_code}"
                throttled = r.status_code == 429
        except requests.RequestException as e:
            msg = str(e)[:120]
        if attempt < retries - 1:
            time.sleep(throttle_waits[min(attempt, len(throttle_waits) - 1)] if throttled else sleep * (attempt + 1))
    if throttled:
        raise GdeltBlocked(msg)
    print(f"  ! GDELT returned no data for {query!r}: {msg}")
    return []


def articles_to_df(articles, query=""):
    cols = ["url", "title", "seendate", "domain", "language", "sourcecountry"]
    df = pd.DataFrame([{c: a.get(c, "") for c in cols} for a in articles], columns=cols)
    df["query"] = query
    return df


def clean_title(t):
    """Drop a trailing ' - Outlet' / ' | Outlet' suffix and extra spaces (only short suffixes)."""
    t = re.sub(r"\s+", " ", str(t)).strip()
    for sep in (" | ", " - ", " \u2013 ", " \u2014 "):
        if sep in t:
            head, tail = t.rsplit(sep, 1)
            if len(tail) <= 35 and len(tail.split()) <= 5 and len(head.split()) >= 3:
                t = head.strip()
    return t


def group_stories(df, sim=0.45, hours=48):
    """Group articles about the same event: TF-IDF on headlines, cosine similarity >= sim, published within `hours`.
    Returns (labels, fitted vectorizer, TF-IDF matrix). Groups are connected components of the similarity graph."""
    vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True, strip_accents="unicode")
    X = vec.fit_transform(df["title_clean"].fillna("").tolist())
    nn = NearestNeighbors(radius=1 - sim, metric="cosine", algorithm="brute").fit(X)
    G = nn.radius_neighbors_graph(X, mode="connectivity").tocoo()
    secs = (df["seen"] - pd.Timestamp("1970-01-01", tz="UTC")).dt.total_seconds().values
    keep = np.abs(secs[G.row] - secs[G.col]) <= hours * 3600
    G = csr_matrix((np.ones(int(keep.sum())), (G.row[keep], G.col[keep])), shape=G.shape)
    _, labels = connected_components(G, directed=False)
    return labels, vec, X


def corroborate(headline, df, vec, X, sim=0.45, days=7, now=None, top=5):
    """How many independent outlets (domains) reported something similar to `headline` in the last `days` days?"""
    q = vec.transform([clean_title(headline)])
    sims = (X @ q.T).toarray().ravel()                # TF-IDF vectors are L2-normalised -> dot product = cosine similarity
    now = now or df["seen"].max()
    recent = (df["seen"] >= now - pd.Timedelta(days=days)).values
    mask = (sims >= sim) & recent
    hits = df[mask].assign(similarity=sims[mask]).sort_values("similarity", ascending=False)
    n_dom = int(hits["domain"].nunique())
    status = "corroborated (3+ outlets)" if n_dom >= 3 else "limited (1-2 outlets)" if n_dom >= 1 else "not found"
    near = df[recent].assign(similarity=sims[recent]).sort_values("similarity", ascending=False)
    near = near[near["similarity"] > 0.12][["title", "domain", "seen", "similarity", "url"]].head(3)
    return {"status": status, "n_articles": len(hits), "n_domains": n_dom, "domains": sorted(hits["domain"].unique().tolist()),
            "top_matches": hits[["title", "domain", "seen", "similarity", "url"]].head(top), "closest": near}


def rss_collect(feeds_csv, out_path, max_per_feed=300):
    """Collect headlines from RSS feeds listed in a CSV (columns: outlet, section, url, country).
    Writes the same columns as the GDELT file (url, title, seendate, domain, language, sourcecountry, query),
    appends to out_path and skips URLs that are already there. Only headlines, links and times are stored."""
    import feedparser, socket
    socket.setdefaulttimeout(30)            # never hang forever on a slow feed
    feeds = pd.read_csv(feeds_csv, comment="#").fillna("")
    rows = []
    for _, f in feeds.iterrows():
        try:
            parsed = feedparser.parse(f["url"], agent=HEADERS["User-Agent"])
        except Exception as e:
            print(f"  ! {f['outlet']} / {f['section']}: {e}"); continue
        if parsed.bozo and not parsed.entries:
            print(f"  ! {f['outlet']} / {f['section']}: feed could not be read ({str(parsed.get('bozo_exception'))[:80]})"); continue
        n = 0
        for e in parsed.entries[:max_per_feed]:
            link = e.get("link", "").strip()
            title = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", e.get("title", ""))).strip()
            if not link or not title:
                continue
            ts = e.get("published_parsed") or e.get("updated_parsed")
            dt = datetime(*ts[:6], tzinfo=timezone.utc) if ts else datetime.now(timezone.utc)
            rows.append({"url": link, "title": title, "seendate": dt.strftime("%Y%m%dT%H%M%SZ"),
                         "domain": urlparse(link).netloc.lower().removeprefix("www."), "language": "English",
                         "sourcecountry": f.get("country", "") or "Unknown", "query": f.get("section", "") or "rss"})
            n += 1
        print(f"  {f['outlet']} / {f['section']}: {n} items")
        time.sleep(1)
    cols = ["url", "title", "seendate", "domain", "language", "sourcecountry", "query"]
    new = pd.DataFrame(rows, columns=cols)
    out_path = Path(out_path); out_path.parent.mkdir(parents=True, exist_ok=True)
    old = pd.read_csv(out_path) if out_path.exists() else pd.DataFrame(columns=cols)
    allr = pd.concat([old, new], ignore_index=True).drop_duplicates(subset=["url"])
    allr.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"RSS: {len(new)} items read, {len(allr) - len(old)} new; {len(allr):,} unique articles in {out_path.name}")
    return allr


def load_live_headlines(raw_dir, max_age_days=30):
    """Load every collected headline file (rss_live*.csv, gdelt_raw.csv) from raw_dir, clean and de-duplicate."""
    raw_dir = Path(raw_dir)
    files = sorted(raw_dir.glob("rss_live*.csv")) + sorted(raw_dir.glob("gdelt_raw.csv"))
    if not files:
        return pd.DataFrame(columns=["url", "title", "seen", "domain", "sourcecountry", "title_clean"])
    df = pd.concat([pd.read_csv(p) for p in files], ignore_index=True).drop_duplicates(subset=["url"])
    df["seen"] = pd.to_datetime(df["seendate"], format="%Y%m%dT%H%M%SZ", errors="coerce", utc=True)
    df = df.dropna(subset=["seen", "title"])
    df = df[df["seen"] >= df["seen"].max() - pd.Timedelta(days=max_age_days)]
    df["title_clean"] = df["title"].apply(clean_title)
    df = df[df["title_clean"].str.split().str.len() >= 3]
    df["sourcecountry"] = df["sourcecountry"].fillna("Unknown")
    return df.drop_duplicates(subset=["title_clean", "domain"]).sort_values("seen").reset_index(drop=True)
