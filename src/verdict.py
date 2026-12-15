"""Verdict logic of Misinformation Radar (decision D22, revised).

The ML score is only ONE signal. It reflects writing patterns, not truth, and on short Pakistani headlines it raised
false alarms (notebook 09), so it is ignored for short texts. 'Likely false' needs EXTERNAL evidence (a fact-check
rated false). 'Not found' never means fake: our live headline sample covers only a few outlets."""
import re

FALSE_RE = re.compile(r"\b(?:false|fake|fabricated|incorrect|hoax|baseless|doctored|manipulated|not true|no evidence|misleading|pants on fire|untrue)\b", re.I)
AMBIG_RE = re.compile(r"(?:partly|partially|half|missing context|unproven|unverified|mixture|exaggerat|outdated|satire|opinion|unclear|needs context|cherry|out of context)", re.I)
MIN_WORDS_FOR_ML = 30          # below this the ML score is not used (notebook 09: unreliable on headlines)


def rating_is_false(rating):
    r = str(rating or "")
    return bool(FALSE_RE.search(r)) and not AMBIG_RE.search(r)


MEANING = {
    "red": "A fact-checker has rated a similar claim as false. Open the fact-check and make sure it is the same claim before you share anything.",
    "green": "Several independent outlets report this, which makes a real event more likely. It is not proof of every detail.",
    "yellow": "There is some outside coverage, but also a warning sign (writing style or very little coverage). Read the original sources before you trust or share it.",
    "orange": "The text looks like the fake-news examples our model learned from, and we found nothing that confirms or denies it. Be careful and check trusted outlets.",
    "grey": "We found no outside evidence either way. That is common for new or local stories and for outlets outside our sample. It does not mean the story is false.",
}


def next_steps(headline, level):
    h = headline.lower()
    steps = ["Search the exact headline in quotation marks and see whether trusted outlets carry it.",
             "Open the original source and check the date, the author and the outlet."]
    if level in ("grey", "orange", "yellow"):
        steps.append("Look for fact-checks (for example AFP Fact Check, Soch Fact Check, Reuters Fact Check).")
    if re.search(r"\b(video|photo|photos|image|footage|clip|screenshot|viral)\b", h):
        steps.append("For videos and photos, run a reverse image search (Google Lens, TinEye) to find the first upload.")
    if level == "red":
        steps = ["Open the fact-check link and compare its claim with your text.", steps[1]]
    return steps


def decide(p_fake, n_words, corro, factchecks, threshold=0.5):
    """Return dict(label, level, meaning, reasons, note). level: red / orange / yellow / green / grey."""
    reasons = []
    ml_usable = n_words >= MIN_WORDS_FOR_ML
    ml_flag = bool(ml_usable and p_fake is not None and p_fake >= threshold)
    n_dom = int((corro or {}).get("n_domains", 0))
    fc_false = [f for f in (factchecks or []) if rating_is_false(f.get("rating"))]
    fc_any = bool(factchecks)

    reasons.append((f"Writing-style score {p_fake:.2f}" + (" (flag)" if ml_flag else " (no flag)")) if ml_usable and p_fake is not None
                   else f"Writing-style score not used: only {n_words} words (minimum {MIN_WORDS_FOR_ML}); it was unreliable on headlines")
    reasons.append(f"Corroboration: {n_dom} independent outlet(s) in the recent headline sample")
    reasons.append(f"Fact-checks found: {len(factchecks or [])}" + (f", of which {len(fc_false)} rated false" if fc_any else ""))

    def out(label, level, note=""):
        return {"label": label, "level": level, "meaning": MEANING[level], "reasons": reasons, "note": note}

    if fc_false:
        return out("Likely false - a fact-check of a similar claim was rated false", "red", "Check that the fact-checked claim really is the same as yours.")
    if n_dom >= 3 and not ml_flag:
        return out("Corroborated - reported by 3+ independent outlets", "green")
    if n_dom >= 3 and ml_flag:
        return out("Corroborated, but the writing style looks like fake news", "yellow")
    if ml_flag and n_dom == 0:
        return out("Suspicious - style warning, and no coverage or fact-check found (unverified)", "orange")
    if ml_flag:
        return out("Unverified - style warning; reported by only 1-2 outlets", "yellow")
    return out("Unverified - no outside evidence found either way", "grey")
