"""Shared text-cleaning helpers (same rules as notebook 01 for ISOT)."""
import re

# name -> regex (matched case-insensitively). Same patterns as notebook 01.
CLUES = {
    "(Reuters) prefix":       r"^.{0,120}?\(Reuters\)\s*[-\u2013\u2014]*\s*",
    "word 'Reuters...'":      r"\w*reuters\w*",
    "21st Century Wire":      r"^.{0,80}?21st\s+Century\s+Wire(?:\s+says)?|21st\s+Century\s+Wire(?:\s+says)?",
    "Featured image ...":     r"\bfeatured image\b[^.\n]{0,120}\.?",
    "Image/Photo/Video via":  r"\b(?:image|photo|video)\s+(?:via|courtesy of|credit)\b[^.\n]{0,120}\.?",
    "pic.twitter.com link":   r"pic\.twitter\.com/\S+",
    "URL":                    r"https?://\S+|www\.\S+",
}
_REMOVE_ORDER = ["word 'Reuters...'", "21st Century Wire", "Featured image ...",
                 "Image/Photo/Video via", "pic.twitter.com link", "URL"]


def strip_clues(t):
    """Remove source clues (agency tags, site names, image credits, links) from one text."""
    if "(Reuters)" in t[:150]:
        t = re.sub(CLUES["(Reuters) prefix"], "", t, count=1, flags=re.I)
    for name in _REMOVE_ORDER:
        t = re.sub(CLUES[name], " ", t, flags=re.I)
    return re.sub(r"\s+", " ", t).strip()


def normalize_for_match(t):
    """Lower-case, keep only letters/digits - used to find the same article in two datasets."""
    return re.sub(r"[^a-z0-9]+", " ", str(t).lower()).strip()
