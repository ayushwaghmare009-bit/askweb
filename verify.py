"""Source-agreement score: how many sources back the answer?

This measures AGREEMENT between sources. It is not a guarantee that the answer is true.
"""
import json
import re
from urllib.parse import urlparse

import llm

TRUSTED_ENDINGS = (".gov", ".gov.in", ".nic.in", ".edu", ".ac.in", ".int")
TRUSTED_SITES = ("wikipedia.org", "britannica.com", "who.int", "nature.com", "bbc.com", "reuters.com")
VALID = ("supports", "contradicts", "unrelated")


def weight(url):
    """Trusted sites count 1.5 times, everything else 1."""
    host = urlparse(url).hostname or ""
    trusted = host.endswith(TRUSTED_ENDINGS) or any(host == s or host.endswith("." + s) for s in TRUSTED_SITES)
    return 1.5 if trusted else 1.0


def score(stances, sources):
    support = against = 0.0
    supporting = 0
    for stance, source in zip(stances, sources):
        if stance == "supports":
            support += weight(source["url"])
            supporting += 1
        elif stance == "contradicts":
            against += weight(source["url"])
    percent = round(100 * support / (support + against)) if support + against else 0
    if supporting < 2:  # one source alone is never "high"
        percent = min(percent, 60)
    label = "High" if percent >= 90 else "Medium" if percent >= 70 else "Low"
    return {"percent": percent, "label": label, "supporting": supporting, "total": len(sources)}


def check(answer, sources):
    """Ask the AI whether each source supports the answer, then score it. Returns None if unsure."""
    listing = "\n\n".join(f"[{i}] {s['text'][:800]}" for i, s in enumerate(sources, 1))
    try:
        raw = llm.complete(
            f"Answer to check:\n{answer[:1500]}\n\nSources:\n{listing}\n\n"
            f"For each of the {len(sources)} sources, does it support the answer's main claims, contradict "
            "them, or is it unrelated? Reply with ONLY a JSON array of exactly "
            f"{len(sources)} strings, each one of: supports, contradicts, unrelated.", 150)
        match = re.search(r"\[.*?\]", raw, re.S)
        stances = json.loads(match.group(0)) if match else []
    except Exception:
        return None
    if not isinstance(stances, list) or not stances:
        return None
    stances = [s if s in VALID else "unrelated" for s in stances][: len(sources)]
    stances += ["unrelated"] * (len(sources) - len(stances))
    return score(stances, sources)