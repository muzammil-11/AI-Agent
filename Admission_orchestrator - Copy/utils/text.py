# =============================
import re
from difflib import SequenceMatcher


def fuzzy_equal(needle: str, haystack: str, threshold: float = 0.7) -> bool:
    needle_norm = re.sub(r"\s+", " ", needle.strip().lower())
    hay_norm = re.sub(r"\s+", " ", haystack.strip().lower())
    ratio = SequenceMatcher(None, needle_norm, hay_norm).ratio()
    return ratio >= threshold