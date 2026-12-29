"""Collects practice (dev) reports from each writer into data/kaggle_split/systems.json for the scoring job."""
import json, random
from radproof.consensus import overlap
from radproof.data import ROOT
from radproof.findings import present
from radproof.mistakes import STATEMENTS

def typical_reports(facts, seed=0):
    """For a set of findings, the training report whose facts agree most with other training reports that have the same findings"""
    split = json.loads((ROOT / "data" / "split.json").read_text(encoding="utf-8"))
    pool = []
    for x in split["train"]:
        t = f"{x['findings']} {x['impression']}"
        if "XXXX" not in t and facts.get(t):
            pool.append((t, frozenset(present(t)) & set(STATEMENTS), facts[t]))
    cache = {}
    def typical(found):
        found = frozenset(found)
        if found not in cache:
            same = [p for p in pool if p[1] == found]
            near = same if len(same) >= 8 else sorted(pool, key=lambda p: -len(p[1] & found) / max(len(p[1] | found), 1))[:40]
            voters = random.Random(seed).sample(near, min(250, len(near)))
            cache[found] = max(same or near, key=lambda p: sum(overlap(p[2], v[2]) for v in voters))[0]
        return cache[found]
    return typical

if __name__ == "__main__":
    read = lambda f: json.loads((ROOT / f).read_text(encoding="utf-8"))
    facts, said = read("results/facts/facts.json"), read("results/detector/said_dev.json")
    typical = typical_reports(facts)
    systems = {n: {x["id"]: x["written"] for x in read(f"results/{f}.json")} for n, f in
               (("untrained", "reports/dev_untuned"), ("first training", "reports/dev_tuned"), ("balanced round 2", "reports_balanced/dev_epoch2"))}
    systems["typical training report for detected findings"] = {i: typical(f) for i, f in said.items()}
    (ROOT / "data" / "kaggle_split" / "systems.json").write_text(json.dumps({"part": "dev", "systems": systems}), encoding="utf-8")
    print({k: len(v) for k, v in systems.items()})
