"""Gemini API (REST). Gemini only EXPLAINS the evidence; it never decides the label.
Needs GEMINI_API_KEY. The model name is chosen automatically from the models the key can use (names change often);
set GEMINI_MODEL to force one. The answer is requested as JSON (summary / limits / next_steps) so that no drafts or
notes can leak into the text; temporary errors (429/5xx) are retried and the next-best model is tried."""
import json, os, re, time
import requests

BASE = "https://generativelanguage.googleapis.com/v1beta"
_CACHE = {"models": None, "variant": {}}      # remembered between calls so the app does not repeat slow steps
_BAD = ("image", "tts", "audio", "live", "embedding", "vision", "robotics", "computer", "learnlm", "gemma", "aqa")


def ranked_models(key, timeout=20):
    """Usable flash models, best first (stable and newest first)."""
    forced = os.environ.get("GEMINI_MODEL")
    if forced:
        return [forced if forced.startswith("models/") else "models/" + forced]
    if _CACHE["models"]:
        return _CACHE["models"]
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
    _CACHE["models"] = sorted(cands, key=score, reverse=True)
    return _CACHE["models"]


def pick_model(key, timeout=20):
    return ranked_models(key, timeout)[0]


def _parse(text):
    """Turn the model answer into {summary, limits, next_steps}; tolerate ```json fences."""
    t = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
    try:
        d = json.loads(t)
        if isinstance(d, dict) and d.get("summary"):
            steps = d.get("next_steps") or []
            return {"summary": str(d["summary"]).strip(), "limits": str(d.get("limits", "")).strip(),
                    "next_steps": [str(s).strip() for s in steps][:4] if isinstance(steps, list) else []}
    except ValueError:
        pass
    return None




def explain(prompt, key, timeout=15, tries=2, max_seconds=90):
    """Return (data, model_name, error)."""

    if not key:
        return None, "", "GEMINI_API_KEY is not set"

    t_end = time.monotonic() + max_seconds
    last = ""

    try:
        models = ranked_models(key)
    except Exception as e:
        return None, "", f"could not list models: {type(e).__name__}: {str(e)[:120]}"

    base_cfg = {
        "temperature": 0.2,
        "maxOutputTokens": 1200
    }

    variants = [
        dict(
            base_cfg,
            responseMimeType="application/json",
            thinkingConfig={"thinkingBudget": 0}
        ),
        dict(
            base_cfg,
            responseMimeType="application/json"
        ),
        dict(base_cfg)
    ]

    for model in models:
        vi = _CACHE["variant"].get(model, 0)

        for attempt in range(tries):

            remaining = t_end - time.monotonic()

            if remaining <= 2:
                return None, "", (
                    (last or "timeout") +
                    f" (gave up after {max_seconds} s)"
                )

            try:
                r = requests.post(
                    f"{BASE}/{model}:generateContent",
                    params={"key": key},
                    timeout=(5, min(timeout, remaining)),
                    json={
                        "contents": [
                            {"parts": [{"text": prompt}]}
                        ],
                        "generationConfig": variants[vi]
                    }
                )

            except requests.RequestException as e:
                last = f"{model}: network error: {str(e)[:100]}"
                continue

            if r.status_code == 400 and vi < len(variants) - 1:
                vi += 1
                _CACHE["variant"][model] = vi
                last = f"{model}: option not accepted, retrying simpler"
                continue

            if r.status_code in (429, 500, 502, 503, 504):
                last = f"{model}: HTTP {r.status_code} (service busy)"
                time.sleep(min(1, max(0, t_end - time.monotonic())))
                continue

            if r.status_code != 200:
                last = f"{model}: HTTP {r.status_code} {r.text[:100]}"
                break

            try:
                cand = r.json()["candidates"][0]

                text = "".join(
                    p.get("text", "")
                    for p in cand["content"]["parts"]
                    if not p.get("thought")
                ).strip()

            except (KeyError, IndexError, ValueError):
                last = f"{model}: empty or blocked answer"
                break

            data = _parse(text)

            if data and cand.get("finishReason") in (None, "STOP"):
                _CACHE["variant"][model] = vi
                return data, model, ""

            last = (
                f"{model}: unusable answer "
                f"(finish reason {cand.get('finishReason')})"
            )
            break

    return None, "", last or "no answer"



def build_prompt(text, p_fake, ml_used, top_fake, top_real, corro, factchecks, verdict):
    fc = "; ".join(f"{f['publisher']}: {f['rating']} - {f['claim_text'][:120]}" for f in factchecks[:4]) or "none found"
    cor = (f"{corro['n_domains']} outlets ({', '.join(corro['domains'][:6])})" if corro["n_domains"] else "none found")
    ml = (f"{p_fake:.2f} (used in the verdict; words towards fake: {', '.join(top_fake) or '-'}; towards real: {', '.join(top_real) or '-'})"
          if ml_used else "not used (the text is too short for a reliable style check)")
    return (
        "You help a student understand the evidence about a news item. Answer ONLY with a JSON object with exactly these keys:\n"
        '{"summary": "2-3 plain sentences describing what the evidence shows",\n'
        ' "limits": "1-2 sentences on what this evidence cannot tell us",\n'
        ' "next_steps": ["3 short, concrete things the reader can check next"]}\n'
        "Rules: do NOT say whether the news is true or false; do not invent facts or sources; write simple English; "
        "the machine-learning score only reflects writing patterns from labelled datasets; 'not found' in the news sample or in "
        "fact-checks does NOT mean fake. No notes, no drafts, nothing outside the JSON.\n\n"
        f"TEXT (shortened): {text[:700]}\n"
        f"ML style score: {ml}\n"
        f"Corroboration in recent headlines: {cor}\n"
        f"Fact-checks found: {fc}\n"
        f"System verdict (rule-based): {verdict}\n")
