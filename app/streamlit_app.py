"""Misinformation Radar - demo app (ML Lab).
Run from the project folder:   python -m streamlit run app/streamlit_app.py
Keys are read from the .env file (FACTCHECK_API_KEY, GEMINI_API_KEY); the app also works without them."""
import os, sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
load_dotenv(ROOT / ".env")

from src.config import MODELS_DIR, DATA_RAW
from src.preprocessing import strip_clues
from src.live import load_live_headlines, group_stories, corroborate
from src.explain import top_terms
from src.factcheck import search_claims
from src.gemini import explain as gemini_explain, build_prompt
from src.verdict import decide, MIN_WORDS_FOR_ML

st.set_page_config(page_title="Misinformation Radar", page_icon="📡", layout="wide")


@st.cache_resource
def load_model():
    p = MODELS_DIR / "stage4_C_Logistic_Regression.joblib"
    return joblib.load(p) if p.exists() else None


@st.cache_resource
def load_index(_stamp):
    df = load_live_headlines(DATA_RAW / "live")
    if len(df) < 5:
        return df, None, None
    _, vec, X = group_stories(df)           # fits the TF-IDF index on the live headlines
    return df, vec, X


def stamp():
    files = sorted((DATA_RAW / "live").glob("rss_live*.csv")) + sorted((DATA_RAW / "live").glob("gdelt_raw.csv"))
    return tuple((f.name, int(f.stat().st_mtime)) for f in files)


model = load_model()
live_df, live_vec, live_X = load_index(stamp())

st.title("📡 Misinformation Radar")
st.caption("A decision aid, not a truth machine. The machine-learning score only reflects **writing patterns**; "
           "the live-news check and fact-check lookup add outside evidence. Gemini only explains the evidence; it never decides.")

with st.sidebar:
    st.header("Settings")
    threshold = st.slider("ML flag threshold (probability of fake style)", 0.3, 0.9, 0.5, 0.05)
    sim = st.slider("Similarity needed to count a headline as 'the same story'", 0.25, 0.8, 0.45, 0.05)
    days = st.slider("Look back (days)", 1, 30, 7)
    st.markdown("---")
    st.write("**Live headline sample**")
    if len(live_df):
        st.write(f"{len(live_df):,} headlines, {live_df['domain'].nunique()} outlets  \n{live_df['seen'].min():%Y-%m-%d} to {live_df['seen'].max():%Y-%m-%d}")
    else:
        st.warning("No live headlines yet (data/raw/live/). Corroboration is unavailable.")
    st.write("**Keys:** Fact Check " + ("✅" if os.environ.get("FACTCHECK_API_KEY") else "❌") + " | Gemini " + ("✅" if os.environ.get("GEMINI_API_KEY") else "❌"))

headline = st.text_input("Headline", placeholder="Paste a news headline")
body = st.text_area("Article text (optional - the ML score needs at least 30 words)", height=160)

if st.button("Analyse", type="primary") and headline.strip():
    text_clean = strip_clues(body) if body.strip() else ""
    content = headline.strip() + ". " + text_clean if text_clean else headline.strip()
    n_words = len(content.split())

    p_fake, top_f, top_r = None, [], []
    if model is not None:
        clf = model["model"]
        X1 = model["vectorizer"].transform([content])
        p_fake = float(clf.predict_proba(X1)[0, 1]) if hasattr(clf, "predict_proba") else float(1 / (1 + np.exp(-clf.decision_function(X1)[0])))
        top_f, top_r = top_terms(model, content)

    if live_vec is not None:
        corro = corroborate(headline, live_df, live_vec, live_X, sim=sim, days=days)
    else:
        corro = {"status": "no live data", "n_articles": 0, "n_domains": 0, "domains": [], "top_matches": pd.DataFrame()}

    fcs, fc_err = search_claims(headline, os.environ.get("FACTCHECK_API_KEY", ""))
    v = decide(p_fake, n_words, corro, fcs, threshold=threshold)

    colors = {"red": "#fde2e1", "orange": "#ffe8cc", "yellow": "#fff6cc", "green": "#dff5e1", "grey": "#eceff1"}
    st.markdown(f"<div style='background:{colors[v['level']]};padding:16px;border-radius:8px;font-size:1.15rem'><b>Verdict:</b> {v['label']}</div>", unsafe_allow_html=True)
    if v.get("note"):
        st.caption(v["note"])

    c1, c2, c3 = st.columns(3)
    with c1:
        st.subheader("1. ML (writing style)")
        if p_fake is None:
            st.error("Model file not found. Run notebook 05 first.")
        else:
            st.metric("Probability of fake style", f"{p_fake:.2f}")
            if n_words < MIN_WORDS_FOR_ML:
                st.warning(f"Only {n_words} words: the score is **not used** in the verdict. On Pakistani headlines the model flagged most credible ones as fake.")
            st.write("**Words pushing towards fake:** " + (", ".join(top_f) or "-"))
            st.write("**Words pushing towards real:** " + (", ".join(top_r) or "-"))
    with c2:
        st.subheader("2. Live corroboration")
        st.metric("Independent outlets", corro["n_domains"])
        st.write(corro["status"])
        if corro["n_domains"]:
            st.write("Outlets: " + ", ".join(corro["domains"][:8]))
            st.dataframe(corro["top_matches"][["title", "domain", "similarity"]].assign(similarity=lambda d: d.similarity.round(2)), hide_index=True)
        else:
            st.caption("Not found does not mean fake: the sample covers only a few outlets and recent days.")
    with c3:
        st.subheader("3. Fact-check lookup")
        if fc_err:
            st.info(fc_err)
        elif not fcs:
            st.write("No fact-check found for this text.")
        for f in fcs[:5]:
            st.markdown(f"**{f['rating'] or '?'}** - {f['publisher']}  \n{f['claim_text'][:160]}  \n[{f['review_url']}]({f['review_url']})")

    with st.expander("How the verdict was reached"):
        for r in v["reasons"]:
            st.write("- " + r)
        st.write("Rules: a fact-check rated false -> *likely false*; 3+ outlets -> *corroborated*; a style flag without any outside evidence -> *suspicious, unverified*; "
                 "otherwise *unverified*. The ML score is ignored for texts under 30 words.")

    st.session_state["evidence"] = dict(content=content, p_fake=p_fake, ml_used=n_words >= MIN_WORDS_FOR_ML, top_f=top_f, top_r=top_r, corro=corro, fcs=fcs, verdict=v["label"])

ev = st.session_state.get("evidence")
if ev:
    st.markdown("---")
    st.subheader("Plain-language explanation (Gemini)")
    if st.button("Explain this result with Gemini"):
        prompt = build_prompt(ev["content"], ev["p_fake"] if ev["p_fake"] is not None else 0.0, ev["ml_used"], ev["top_f"], ev["top_r"], ev["corro"], ev["fcs"], ev["verdict"])
        with st.spinner("Asking Gemini..."):
            text, model_name, err = gemini_explain(prompt, os.environ.get("GEMINI_API_KEY", ""))
        if err:
            st.error(err)
        else:
            st.write(text); st.caption(f"Generated by {model_name}. Gemini explains the evidence; the verdict above comes from the rules.")
