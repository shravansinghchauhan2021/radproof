"""Ways to turn 12 drafts into one report, compared on practice patients. Everything a way uses comes from training patients or the drafts."""
import json, random
from radproof.consensus import clean, overlap
from radproof.data import ROOT
from radproof.findings import present
from radproof.mistakes import STATEMENTS

KEYS = set(STATEMENTS)

def library(facts, size=60, seed=0):
    """{finding set: fact lists of up to `size` training reports with exactly those findings}"""
    split = json.loads((ROOT / "data" / "split.json").read_text(encoding="utf-8"))
    groups = {}
    for x in split["train"]:
        t = f"{x['findings']} {x['impression']}"
        if "XXXX" not in t and facts.get(t):
            groups.setdefault(frozenset(present(t) & KEYS), []).append(facts[t])
    rng = random.Random(seed)
    return {k: rng.sample(v, min(size, len(v))) for k, v in groups.items()}

def pick(drafts, hint, facts, lib, way):
    """way: 'first', 'agree' (most agreed-on draft), 'match' (drafts that state exactly the detector's findings, then most agreed-on),
    'match+library' (as 'match', but also agreeing with training reports that have those findings)"""
    texts = [clean(t) for t in drafts]
    if way == "first":
        return drafts[0]
    keep = list(range(len(texts)))
    if way.startswith("match"):
        keep = [i for i in keep if present(texts[i]) & KEYS == hint] or keep
    voters = [facts[texts[i]] for i in range(len(texts))]
    if way == "match+library":
        voters += lib.get(frozenset(hint), [])
    def agreement(i):
        own = facts[texts[i]]
        others = [v for j, v in enumerate(voters) if j != i]
        return sum(overlap(own, v) for v in others) / max(len(others), 1)
    return drafts[max(keep, key=agreement)]
