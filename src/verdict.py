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


def decide(p_fake, n_words, corro, factchecks, threshold=0.5):
    """Return dict(label, level, reasons). level: red / orange / yellow / green / grey."""
    reasons = []
    ml_usable = n_words >= MIN_WORDS_FOR_ML
    ml_flag = bool(ml_usable and p_fake is not None and p_fake >= threshold)
    n_dom = int((corro or {}).get("n_domains", 0))
    fc_false = [f for f in (factchecks or []) if rating_is_false(f.get("rating"))]
    fc_any = bool(factchecks)

    reasons.append(f"ML score {p_fake:.2f}" + (" (flag)" if ml_flag else " (no flag)") if ml_usable and p_fake is not None
                   else f"ML score not used: the text has only {n_words} words (minimum {MIN_WORDS_FOR_ML}); it was unreliable on headlines")
    reasons.append(f"Corroboration: {n_dom} independent outlet(s) in the recent headline sample")
    reasons.append(f"Fact-checks found: {len(factchecks or [])}" + (f", of which {len(fc_false)} rated false" if fc_any else ""))

    if fc_false:
        return {"label": "Likely false - a fact-check of a similar claim was rated false", "level": "red", "reasons": reasons,
                "note": "Check that the fact-checked claim really is the same as yours."}
    if n_dom >= 3 and not ml_flag:
        return {"label": "Corroborated - reported by 3+ independent outlets", "level": "green", "reasons": reasons,
                "note": "Corroboration means several outlets report it; it does not prove it is true."}
    if n_dom >= 3 and ml_flag:
        return {"label": "Corroborated, but the writing style looks like fake news - check the sources", "level": "yellow", "reasons": reasons, "note": ""}
    if ml_flag and n_dom == 0:
        return {"label": "Suspicious - style flag, no corroboration and no fact-check found (unverified)", "level": "orange", "reasons": reasons,
                "note": "Not found does not mean fake: our headline sample covers only a few outlets."}
    if ml_flag:
        return {"label": "Unverified - style flag; reported by only 1-2 outlets", "level": "yellow", "reasons": reasons, "note": ""}
    return {"label": "Unverified - no red flags, but no independent confirmation", "level": "grey", "reasons": reasons, "note": ""}
