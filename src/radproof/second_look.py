"""Second look: the checker is asked "There is X." for every finding. A finding the report states is doubted when the answer is low, and a
finding the report leaves out is suggested when the answer is high. The two cut-offs are chosen on practice patients only."""
import json, math, random
from radproof.data import ROOT
from radproof.findings import present
from radproof.mistakes import STATEMENTS

GRID = [i / 40 for i in range(41)]

def priors():
    """How common each finding is among training patients. The checker was trained on half true, half false, so it overrates rare ones."""
    train = json.loads((ROOT / "data" / "split.json").read_text(encoding="utf-8"))["train"]
    found = [present(f"{x['findings']} {x['impression']}") for x in train]
    return {k: sum(k in f for f in found) / len(found) for k in STATEMENTS}

def correct(score, prior):
    """Turns an answer learned at 50/50 into a probability at the real rate (Bayes' rule on the odds)"""
    score = min(max(score, 1e-4), 1 - 1e-4)
    return 1 / (1 + math.exp(-(math.log(score / (1 - score)) + math.log(prior / (1 - prior)))))

def load(checked, reports, prior):
    """[(findings written, true findings, {finding: answer})], one per patient, over the 11 findings the checker was trained on"""
    answers = {}
    for r in checked:
        if r["kind"] == "question":
            answers.setdefault(r["id"], {})[r["finding"]] = correct(r["score"], prior[r["finding"]])
    return [(present(x["written"]) & set(STATEMENTS), present(x["radiologist"]) & set(STATEMENTS), answers[x["id"]]) for x in sorted(reports, key=lambda x: x["id"])]

def apply(written, answer, doubt, suggest):
    return {k for k in STATEMENTS if (answer[k] >= doubt if k in written else answer[k] >= suggest)}

def count(patients, doubt=0.0, suggest=2.0):
    sets = [(apply(w, a, doubt, suggest), t) for w, t, a in patients]
    hit, said, real = sum(len(s & t) for s, t in sets), sum(len(s) for s, _ in sets), sum(len(t) for _, t in sets)
    return {"found": hit, "missed": real - hit, "invented": said - hit, "f1": round(2 * hit / (said + real), 3) if said + real else 0}

def choose(patients):
    return max(((d, s) for d in GRID for s in GRID if s >= d), key=lambda c: count(patients, *c)["f1"])

def cross_validated(patients, folds=5):
    """Every patient is scored with cut-offs chosen on the other patients, so the result is not flattered."""
    order = list(range(len(patients))); random.Random(7).shuffle(order)
    total = {"found": 0, "missed": 0, "invented": 0}
    for f in range(folds):
        part = set(order[f::folds])
        c = count([patients[i] for i in part], *choose([p for i, p in enumerate(patients) if i not in part]))
        for k in total: total[k] += c[k]
    return {**total, "f1": round(2 * total["found"] / (2 * total["found"] + total["missed"] + total["invented"]), 3)}

if __name__ == "__main__":
    read = lambda f: json.loads((ROOT / "results" / f).read_text(encoding="utf-8"))
    checked, out, prior = read("checker_real/checked_real_dev.json"), {}, priors()
    print({k: round(v, 3) for k, v in prior.items()})
    for name, file in (("balanced round 2", "reports_balanced/dev_epoch2.json"), ("untuned", "reports/dev_untuned.json")):
        p = load(checked, read(file), prior)
        none = [(set(), t, a) for _, t, a in p]
        best = choose(p)
        out[name] = {"report alone": count(p), "with second look (cross-validated)": cross_validated(p), "checker alone (cross-validated)": cross_validated(none), "cut-offs [doubt, suggest]": best}
        print(name, json.dumps(out[name], indent=1))
    (ROOT / "results" / "second_look_dev.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
