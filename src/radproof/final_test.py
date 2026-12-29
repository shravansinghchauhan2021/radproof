"""Scores the locked test once, with the settings in results/frozen.json. Nothing is chosen here."""
import json, random, sys
from radproof.checked import auroc
from radproof.compare import f1
from radproof.data import ROOT
from radproof.findings import present, score
from radproof.mistakes import STATEMENTS
from radproof.real import questions
from radproof.second_look import count, load, priors

def prepare():
    """Planted mistakes and one question per finding for the test patients, to be answered by the checker"""
    test = json.loads((ROOT / "data" / "split.json").read_text(encoding="utf-8"))["test"]
    planted = [r for r in json.loads((ROOT / "data" / "sentences_test.json").read_text(encoding="utf-8")) if r["kind"] != "real"]
    asked = questions([{"id": x["id"], "radiologist": f"{x['findings']} {x['impression']}"} for x in test])
    (ROOT / "data" / "kaggle_split" / "sentences_final_test.json").write_text(json.dumps(planted + asked), encoding="utf-8")
    print(len(planted), "planted and", len(asked), "questions for", len(test), "patients")

def spread(values):
    values = sorted(values)
    return [round(values[int(0.025 * len(values))], 3), round(values[int(0.975 * len(values)) - 1], 3)]

def main():
    read = lambda f: json.loads((ROOT / "results" / f).read_text(encoding="utf-8"))
    frozen, checked, rng, out = read("frozen.json"), read("test/checked_test.json"), random.Random(0), {}
    reports = {n: sorted(read(f"test/test_{n}.json"), key=lambda x: x["id"]) for n in ("untuned", "tuned")}
    n = len(reports["tuned"])
    draws = [[rng.randrange(n) for _ in range(n)] for _ in range(2000)]
    counts = {}
    for name, rows in reports.items():
        sets = [(present(x["written"]), present(x["radiologist"])) for x in rows]
        counts[name] = [(len(w & t), len(w), len(t)) for w, t in sets]
        out[name] = {**score([(x["written"], x["radiologist"]) for x in rows]), "f1_95": spread(f1([counts[name][i] for i in d]) for d in draws),
                     "sick_flagged": f"{sum(bool(w) for w, t in sets if t)}/{sum(bool(t) for _, t in sets)}",
                     "healthy_flagged": f"{sum(bool(w) for w, t in sets if not t)}/{sum(not t for _, t in sets)}", "different_reports": len({x["written"] for x in rows})}
    out["f1 gain from training, 95%"] = spread(f1([counts["tuned"][i] for i in d]) - f1([counts["untuned"][i] for i in d]) for d in draws)

    planted = [r for r in checked if r["kind"] != "question"]
    for key, label in (("score", "checker on planted mistakes"), ("similarity", "untrained MedSigLIP on planted mistakes")):
        out[label] = {k: auroc([{"label": r["label"], "score": r[key]} for r in planted if k in ("all", r["kind"])]) for k in ("all", "presence", "borrowed", "side")}
    patients = load(checked, reports["tuned"], priors())
    claims = lambda ps: [{"label": int(k in t), "score": a[k]} for w, t, a in ps for k in w]
    out["checker on the AI's real disease claims"] = {"auroc": auroc(claims(patients)), "95": spread(x for x in (auroc(claims([patients[i] for i in d])) for d in draws[:500]) if x is not None)}
    out["checker spotting findings the report left out"] = auroc([{"label": int(k in t), "score": a[k]} for w, t, a in patients for k in STATEMENTS if k not in w])
    cut = frozen["second_look_for_f1"]
    out["report alone"], out["with second look"] = count(patients), count(patients, cut["doubt"], cut["suggest"])
    flag = frozen["website_flags"]
    c, missed = claims(patients), [(k in t) for w, t, a in patients for k in STATEMENTS if k not in w and a[k] >= flag["suggest"]]
    doubted = [r["label"] for r in c if r["score"] < flag["doubt"]]
    out["website flags"] = {"wrong claims doubted": f"{doubted.count(0)}/{sum(not r['label'] for r in c)}", "right claims doubted": f"{doubted.count(1)}/{sum(r['label'] for r in c)}",
                            "suggestions right": f"{sum(missed)}/{len(missed)}"}
    out["checker by finding"] = {f: [auroc([r for r in checked if r["kind"] == "question" and r["finding"] == f]), sum(r["label"] for r in checked if r.get("finding") == f)] for f in STATEMENTS}
    (ROOT / "results" / "test" / "final.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))

if __name__ == "__main__":
    prepare() if sys.argv[1:] == ["prepare"] else main()
