"""Gemini API (REST). Gemini only EXPLAINS the evidence; it never decides the label.
Needs GEMINI_API_KEY. The model name is chosen automatically from the models the key can use (names change often);
set GEMINI_MODEL to force one."""
import os, re
import requests

BASE = "https://generativelanguage.googleapis.com/v1beta"
_BAD = ("image", "tts", "audio", "live", "embedding", "vision", "robotics", "computer", "learnlm", "gemma", "aqa")


def pick_model(key, timeout=20):
    forced = os.environ.get("GEMINI_MODEL")
    if forced:
        return forced if forced.startswith("models/") else "models/" + forced
    r = requests.get(f"{BASE}/models", params={"key": key, "pageSize": 200}, timeout=timeout)
    r.raise_for_status()
    cands = [m["name"] for m in r.json().get("models", []) if "generateContent" in m.get("supportedGenerationMethods", [])
             and "flash" in m["name"].lower() and not any(b in m["name"].lower() for b in _BAD)]
    if not cands:
        raise RuntimeError("no Gemini flash model with generateContent is available for this key")
    def score(n):
        nums = tuple(int(x) for x in re.findall(r"\d+", n)[:3]) or (0,)
        stable = not any(w in n.lower() for w in ("preview", "exp", "lite", "thinking", "-latest"))
        return (stable, nums)
    return sorted(cands, key=score, reverse=True)[0]


def explain(prompt, key, timeout=60):
    """Return (text, model_name, error)."""
    if not key:
        return "", "", "GEMINI_API_KEY is not set"
    try:
        model = pick_model(key)
        r = requests.post(f"{BASE}/{model}:generateContent", params={"key": key}, timeout=timeout,
                          json={"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.2, "maxOutputTokens": 600}})
        if r.status_code != 200:
            return "", model, f"API error {r.status_code}: {r.text[:160]}"
        parts = r.json()["candidates"][0]["content"]["parts"]
        return "".join(p.get("text", "") for p in parts).strip(), model, ""
    except Exception as e:                                   # network, parsing, blocked response ...
        return "", "", f"{type(e).__name__}: {str(e)[:140]}"


def build_prompt(text, p_fake, ml_used, top_fake, top_real, corro, factchecks, verdict):
    fc = "; ".join(f"{f['publisher']}: {f['rating']} - {f['claim_text'][:120]}" for f in factchecks[:4]) or "none found"
    cor = (f"{corro['n_domains']} outlets ({', '.join(corro['domains'][:6])})" if corro["n_domains"] else "none found")
    return (
        "You explain the evidence about a news item to a student in plain English, in 4 to 6 sentences.\n"
        "Rules: do NOT say whether the news is true or false and do not invent facts. Say that the machine-learning score only reflects "
        "writing patterns learned from labelled datasets, and that 'not found' in the news sample or in fact-checks does not mean fake. "
        "Mention what the reader could check next.\n\n"
        f"TEXT (shortened): {text[:700]}\n"
        f"ML score (probability of 'fake' style): {p_fake:.2f}; used in the verdict: {ml_used}\n"
        f"Words pushing towards fake: {', '.join(top_fake) or '-'}; towards real: {', '.join(top_real) or '-'}\n"
        f"Corroboration in recent headlines: {cor}\n"
        f"Fact-checks found: {fc}\n"
        f"System verdict (rule-based): {verdict}\n")
