"""Keyword-rule urgency label: High, Medium or Low."""
import re

RULES = {
    "High": [r"urgent(ly)?", "immediately", "asap", "emergency", "right now", "fraud",
             "hacked", "unauthori[sz]ed", "stolen", "charged twice", "locked out",
             "someone else"],
    "Medium": ["not working", "can't", "cannot", "unable", "error", "fail(ed|s)?",
               "declined", "crash(es|ed|ing)?", "still", "missing", "wrong", "delayed", "complain(t)?",
               "never arrive[sd]?"],
}
NEGATION = r"\b(?:not|no|isn't)\s+(?:an?\s+|very\s+)?$"


def urgency(text: str) -> tuple[str, list[str]]:
    """Return (level, matched keywords). Highest matching level wins."""
    text = text.lower().replace("’", "'")
    for level, patterns in RULES.items():
        hits = [m.group() for p in patterns for m in re.finditer(rf"\b(?:{p})\b", text)
                if not re.search(NEGATION, text[:m.start()])]
        if hits:
            return level, hits
    return "Low", []
