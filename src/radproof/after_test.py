"""Extra analysis written AFTER the locked test was read. Cut-offs stay as frozen; these are not pre-planned results and must be labelled so."""
import json, random
from radproof.compare import f1
from radproof.data import ROOT
from radproof.final_test import spread
from radproof.second_look import apply, count, load, priors

def main():
    read = lambda f: json.loads((ROOT / "results" / f).read_text(encoding="utf-8"))
    checked, prior, cut = read("test/checked_test.json"), priors(), read("frozen.json")["second_look_for_f1"]
    tuned, untuned = (load(checked, read(f"test/test_{n}.json"), prior) for n in ("tuned", "untuned"))
    nothing = [(set(), t, a) for _, t, a in tuned]
    ways = {"untrained writer": (untuned, 0, 2), "trained writer": (tuned, 0, 2), "untrained writer + second look": (untuned, cut["doubt"], cut["suggest"]),
            "trained writer + second look": (tuned, cut["doubt"], cut["suggest"]), "checker alone": (nothing, 0, cut["suggest"])}
    rng, n = random.Random(0), len(tuned)
    draws = [[rng.randrange(n) for _ in range(n)] for _ in range(2000)]
    per, out = {}, {}
    for name, (patients, d, s) in ways.items():
        per[name] = [(len(x & t), len(x), len(t)) for x, t in ((apply(w, a, d, s), t) for w, t, a in patients)]
        out[name] = {**count(patients, d, s), "f1_95": spread(f1([per[name][i] for i in dr]) for dr in draws)}
    for a, b in (("trained writer + second look", "trained writer"), ("trained writer + second look", "untrained writer"),
                 ("untrained writer + second look", "untrained writer"), ("trained writer + second look", "checker alone"), ("trained writer + second look", "untrained writer + second look")):
        out[f"gain: {a} over {b}, 95%"] = spread(f1([per[a][i] for i in dr]) - f1([per[b][i] for i in dr]) for dr in draws)
    (ROOT / "results" / "test" / "after_test.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))

if __name__ == "__main__":
    main()
