"""Picks one of several drafts: the one whose medical facts agree most with the other drafts (minimum Bayes risk decoding).
The most likely wording is often a short, unusual report; the most agreed-on draft is closer to what radiologists usually write."""
import re

clean = lambda t: re.sub(r"[^\w.]*\b(findings|impression)\W*:\W*", " ", t, flags=re.I).strip() or "none"

def overlap(a, b):
    """RadGraph "partial" F1 between two fact lists"""
    a, b = {tuple(x) for x in a}, {tuple(x) for x in b}
    return 2 * len(a & b) / (len(a) + len(b)) if a and b else 0.0

def pick(drafts, facts, pool=None):
    """drafts: texts to choose from. facts: {text: fact list}. pool: texts to agree with (the drafts themselves if not given)."""
    voters = pool or drafts
    def agreement(i):
        others = voters if pool else voters[:i] + voters[i + 1:]
        return sum(overlap(facts[drafts[i]], facts[o]) for o in others) / max(len(others), 1)
    return drafts[max(range(len(drafts)), key=agreement)]
