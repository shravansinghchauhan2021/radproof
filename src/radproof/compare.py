"""Compares report writers on practice patients: findings found, missed and invented, with a 95% range from resampling patients."""
import json, random
from radproof.data import ROOT
from radproof.findings import present, score

FILES = {"untuned": "reports/dev_untuned", "first training": "reports/dev_tuned", **{f"balanced round {e}": f"reports_balanced/dev_epoch{e}" for e in (1, 2, 3)}}

def f1(rows):
    total = sum(s + r for _, s, r in rows)
    return 2 * sum(h for h, _, _ in rows) / total if total else 0.0

if __name__ == "__main__":
    rng, counts, result = random.Random(0), {}, {}
    for name, file in FILES.items():
        rows = sorted(json.loads((ROOT / "results" / f"{file}.json").read_text(encoding="utf-8")), key=lambda x: x["id"])
        found = [(present(x["written"]), present(x["radiologist"])) for x in rows]
        counts[name] = [(len(w & r), len(w), len(r)) for w, r in found]
        result[name] = {**score([(x["written"], x["radiologist"]) for x in rows]), "different_reports": len({x["written"] for x in rows}),
                        "sick_flagged": f"{sum(bool(w) for w, r in found if r)}/{sum(bool(r) for _, r in found)}",
                        "healthy_flagged": f"{sum(bool(w) for w, r in found if not r)}/{sum(not r for _, r in found)}"}
    n = len(rows)
    draws = [[rng.randrange(n) for _ in range(n)] for _ in range(2000)]
    for name, c in counts.items():
        gain = sorted(f1([c[i] for i in d]) - f1([counts["untuned"][i] for i in d]) for d in draws)
        result[name]["f1_gain_over_untuned_95"] = [round(gain[50], 3), round(gain[1949], 3)]
        print(name, result[name])
    (ROOT / "results" / "compare_dev.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
