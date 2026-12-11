"""Google Fact Check Tools API lookup (needs FACTCHECK_API_KEY in the environment or .env)."""
import requests

API = "https://factchecktools.googleapis.com/v1alpha1/claims:search"


def search_claims(query, key, language="en", page_size=8, timeout=20):
    """Return (results, error). results: list of dicts (claim_text, claimant, publisher, rating, review_url, review_date)."""
    if not key:
        return [], "FACTCHECK_API_KEY is not set"
    try:
        r = requests.get(API, params={"query": query[:300], "languageCode": language, "pageSize": page_size, "key": key}, timeout=timeout)
    except requests.RequestException as e:
        return [], f"network error: {str(e)[:100]}"
    if r.status_code != 200:
        return [], f"API error {r.status_code}: {r.text[:120]}"
    out = []
    for c in r.json().get("claims", []):
        for rev in c.get("claimReview", [])[:1]:
            out.append({"claim_text": c.get("text", ""), "claimant": c.get("claimant", ""), "publisher": rev.get("publisher", {}).get("name", ""),
                        "rating": rev.get("textualRating", ""), "review_url": rev.get("url", ""), "review_date": rev.get("reviewDate", "")})
    return out, ""
