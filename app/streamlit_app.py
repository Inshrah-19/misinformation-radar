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
from src.verdict import decide, next_steps, MIN_WORDS_FOR_ML

st.set_page_config(page_title="Misinformation Radar", page_icon="📡", layout="wide")
EXAMPLES = ["Government announces new relief package for flood victims in Sindh",
            "Video shows Pakistan army chief announcing a new tax on all mobile phones",
            "Imran Khan will be released soon"]


@st.cache_resource
def load_model():
    p = MODELS_DIR / "stage4_C_Logistic_Regression.joblib"
    return joblib.load(p) if p.exists() else None


@st.cache_resource
def load_index(_stamp):
    df = load_live_headlines(DATA_RAW / "live")
    if len(df) < 5:
        return df, None, None
    _, vec, X = group_stories(df)
    return df, vec, X


def stamp():
    d = DATA_RAW / "live"
    files = sorted(d.glob("rss_live*.csv")) + sorted(d.glob("gdelt_raw.csv"))
    return tuple((f.name, int(f.stat().st_mtime)) for f in files)


def local_explanation(v, n_dom, fcs, ml_used):
    """Built-in plain explanation, used when Gemini is not available."""
    parts = [f"Outside coverage: {n_dom} independent outlet(s) in our recent headline sample" + (" reported something similar." if n_dom else ".")]
    parts.append(f"Fact-checks: {len(fcs)} found." if fcs else "Fact-checks: none found for this text.")
    parts.append("The writing-style check was used." if ml_used else "The writing-style check was skipped because the text is too short for it.")
    return {"summary": " ".join(parts), "limits": v["meaning"], "next_steps": next_steps("", v["level"])[:3]}


model = load_model()
live_df, live_vec, live_X = load_index(stamp())

with st.sidebar:
    st.header("Settings")
    sim = st.slider("How similar must a headline be to count as the same story?", 0.2, 0.8, 0.35, 0.05)
    days = st.slider("Look back (days)", 1, 30, 7)
    threshold = st.slider("Writing-style warning threshold", 0.3, 0.9, 0.5, 0.05)
    st.markdown("---")
    st.write("**Recent headline sample**")
    if len(live_df):
        st.write(f"{len(live_df):,} headlines from {live_df['domain'].nunique()} outlets  \n{live_df['seen'].min():%d %b} to {live_df['seen'].max():%d %b %Y}")
    else:
        st.warning("No headlines collected yet (data/raw/live/).")
    st.write("**Keys:** Fact Check " + ("✅" if os.environ.get("FACTCHECK_API_KEY") else "❌") + " | Gemini " + ("✅" if os.environ.get("GEMINI_API_KEY") else "❌"))

st.title("📡 Misinformation Radar")
st.markdown("**Check a news headline against recent news and fact-checkers.** This tool helps you decide what to check next; it does not tell you what is true.")
st.caption("It looks for (1) other news outlets reporting the same story, (2) fact-checks of similar claims, and (3) for longer texts, whether the writing style resembles fake news examples. Gemini only explains the evidence.")

if "headline" not in st.session_state:
    st.session_state["headline"] = ""
ex_cols = st.columns(len(EXAMPLES) + 1)
ex_cols[0].write("Try an example:")
for i, ex in enumerate(EXAMPLES):
    if ex_cols[i + 1].button(ex[:38] + "...", key=f"ex{i}", help=ex):
        st.session_state["headline"] = ex

headline = st.text_input("Headline", key="headline", placeholder="Paste a news headline")
with st.expander("Optional: add the article text for a writing-style check (needs 30+ words)"):
    body = st.text_area("Article text", height=140, label_visibility="collapsed")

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
        corro = {"status": "no live data", "n_articles": 0, "n_domains": 0, "domains": [], "top_matches": pd.DataFrame(), "closest": pd.DataFrame()}
    fcs, fc_err = search_claims(headline, os.environ.get("FACTCHECK_API_KEY", ""))
    v = decide(p_fake, n_words, corro, fcs, threshold=threshold)
    ml_used = n_words >= MIN_WORDS_FOR_ML

    colors = {"red": "#fde2e1", "orange": "#ffe8cc", "yellow": "#fff6cc", "green": "#dff5e1", "grey": "#eceff1"}
    st.markdown(f"<div style='background:{colors[v['level']]};padding:18px;border-radius:10px'>"
                f"<div style='font-size:1.25rem'><b>{v['label']}</b></div><div style='margin-top:6px'>{v['meaning']}</div></div>", unsafe_allow_html=True)
    if v.get("note"):
        st.caption(v["note"])

    st.markdown("#### What we found")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("**📰 Other news outlets**")
        if corro["n_domains"]:
            st.success(f"{corro['n_domains']} outlet(s) reported something similar")
            st.write(", ".join(corro["domains"][:8]))
        else:
            st.info("No outlet in our recent sample reported the same story")
            if len(corro.get("closest", [])):
                st.caption("Closest headlines (not similar enough to count):")
                for _, r in corro["closest"].iterrows():
                    st.caption(f"• [{r['domain']}] {r['title'][:90]}")
    with c2:
        st.markdown("**🔎 Fact-checkers**")
        if fc_err:
            st.warning(f"Lookup not available: {fc_err}")
        elif fcs:
            st.warning(f"{len(fcs)} possibly related fact-check(s)")
            for f in fcs[:4]:
                st.markdown(f"**{f['rating'] or '?'}** - {f['publisher']}  \n{f['claim_text'][:140]}  \n[open fact-check]({f['review_url']})")
        else:
            st.info("No fact-check found for this text")
    with c3:
        st.markdown("**✍️ Writing style**")
        if not ml_used:
            st.info("Skipped: a headline alone is too short for a reliable style check. Add the article text to enable it.")
        elif p_fake is not None and p_fake >= threshold:
            st.warning("Resembles the fake-news examples the model learned from")
        else:
            st.success("No style warning")

    st.markdown("#### What you can do next")
    for s_ in next_steps(headline, v["level"]):
        st.markdown(f"- {s_}")

    with st.expander("Technical details"):
        for r in v["reasons"]:
            st.write("- " + r)
        if p_fake is not None:
            st.write(f"Writing-style probability: **{p_fake:.2f}** ({'used' if ml_used else 'shown for information only, not used'})")
            st.write("Words pushing towards fake: " + (", ".join(top_f) or "-"))
            st.write("Words pushing towards real: " + (", ".join(top_r) or "-"))
        if len(corro["top_matches"]):
            st.dataframe(corro["top_matches"][["title", "domain", "similarity"]].assign(similarity=lambda d: d.similarity.round(2)), hide_index=True)
        st.caption("Rules: a fact-check rated false -> likely false; 3+ outlets -> corroborated; a style warning with no outside evidence -> suspicious (unverified); otherwise unverified. The style score is ignored for texts under 30 words.")

    st.session_state["evidence"] = dict(content=content, p_fake=p_fake, ml_used=ml_used, top_f=top_f, top_r=top_r, corro=corro, fcs=fcs, v=v)
    st.session_state.pop("explanation", None)

ev = st.session_state.get("evidence")
if ev:
    st.markdown("---")
    st.markdown("#### Explain it in plain words")
    if st.button("Explain this result with Gemini"):
        prompt = build_prompt(ev["content"], ev["p_fake"] if ev["p_fake"] is not None else 0.0, ev["ml_used"], ev["top_f"], ev["top_r"], ev["corro"], ev["fcs"], ev["v"]["label"])
        with st.spinner("Asking Gemini (this can take a few seconds)..."):
            data, model_name, err = gemini_explain(prompt, os.environ.get("GEMINI_API_KEY", ""))
        if data:
            st.session_state["explanation"] = (data, f"Written by {model_name}. Gemini explains the evidence; the verdict comes from the rules.")
        else:
            st.session_state["explanation"] = (local_explanation(ev["v"], ev["corro"]["n_domains"], ev["fcs"], ev["ml_used"]),
                                               f"Gemini was not available ({err}). This is the built-in explanation.")
    if "explanation" in st.session_state:
        data, caption = st.session_state["explanation"]
        st.markdown(f"**What the evidence shows.** {data['summary']}")
        if data.get("limits"):
            st.markdown(f"**What it cannot tell us.** {data['limits']}")
        if data.get("next_steps"):
            st.markdown("**What to check next**")
            for s_ in data["next_steps"]:
                st.markdown(f"- {s_}")
        st.caption(caption)
