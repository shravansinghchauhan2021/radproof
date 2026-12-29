"""Disease detector: one simple classifier per finding on top of frozen X-ray features. Strength and cut-offs are chosen by cross-validation on
training patients, so practice (dev) scores are not flattered. Test patients are only read when 'test' is asked for."""
import json, sys, warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler
from radproof.data import ROOT
from radproof.findings import present
from radproof.mistakes import STATEMENTS

warnings.filterwarnings("ignore")
KEYS, STRENGTHS = list(STATEMENTS), [1e-5, 1e-4, 1e-3]

def table(folder, file, ids_file):
    a = np.load(ROOT / "results" / folder / file).astype(np.float32)
    return dict(zip(json.loads((ROOT / "results" / folder / ids_file).read_text()), a))

def sources():
    """{name: {patient: features}}. A patient without a side view gets zeros after scaling."""
    out = {"medsiglip": table("image_features", "pooled.npy", "ids.json")}
    if (ROOT / "results/other_features/other.npy").exists():
        out["other hospitals"] = table("other_features", "other.npy", "other_ids.json")
    if (ROOT / "results/lateral_features/lateral.npy").exists():
        out["side view"] = table("lateral_features", "lateral.npy", "lateral_ids.json")
    return out

def matrix(source, ids, fit_ids):
    have = [i for i in fit_ids if i in source]
    scale = StandardScaler().fit(np.stack([source[i] for i in have]))
    return np.stack([scale.transform(source[i][None])[0] if i in source else np.zeros(scale.n_features_in_, np.float32) for i in ids])

def model(c):
    return LogisticRegression(C=c, max_iter=300, class_weight="balanced")

def fit(x, y, new):
    """Out-of-fold log-odds on training patients, and log-odds for new patients, at the strength with the best cross-validated AUROC"""
    best = None
    for c in STRENGTHS:
        oof = np.zeros(len(y))
        for a, b in StratifiedKFold(5, shuffle=True, random_state=0).split(x, y):
            oof[b] = model(c).fit(x[a], y[a]).decision_function(x[b])
        auc = roc_auc_score(y, oof)
        if best is None or auc > best[0]: best = (auc, c, oof)
    return best[2], model(best[1]).fit(x, y).decision_function(new)

def f1(said, truth):
    return 2 * (said & truth).sum() / max(said.sum() + truth.sum(), 1)

def cutoffs(scores, truth):
    """One cut-off per finding, improved in turn so that the F1 over all findings together is highest"""
    grid = [np.append(np.quantile(scores[:, k], np.linspace(0.5, 0.995, 80)), np.inf) for k in range(len(KEYS))]
    cut = np.array([np.quantile(scores[:, k], 1 - truth[:, k].mean()) for k in range(len(KEYS))])
    for _ in range(4):
        for k in range(len(KEYS)):
            tries = []
            for g in grid[k]:
                c = cut.copy(); c[k] = g; tries.append(f1(scores >= c, truth))
            cut[k] = grid[k][int(np.argmax(tries))]
    return cut

def main(part="dev"):
    split = json.loads((ROOT / "data" / "split.json").read_text(encoding="utf-8"))
    ids = {p: [x["id"] for x in split[p]] for p in ("train", part)}
    truth = {p: np.array([[k in present(f"{x['findings']} {x['impression']}") for k in KEYS] for x in split[p]]) for p in ids}
    src, oof, new, report = sources(), {}, {}, {}
    for name, s in src.items():
        a, b = (matrix(s, ids[p], ids["train"]) for p in ("train", part))
        pairs = [fit(a, truth["train"][:, k], b) for k in range(len(KEYS))]
        oof[name], new[name] = (np.stack([p[i] for p in pairs], 1) for i in (0, 1))
    rank = lambda z, ref: (z - ref.mean(0)) / ref.std(0)
    names = list(src)
    best = None
    for combo in [(n,) for n in names] + ([tuple(names[:2]), tuple(names)] if len(names) > 1 else []):
        a = sum(rank(oof[n], oof[n]) for n in combo) / len(combo)
        b = sum(rank(new[n], oof[n]) for n in combo) / len(combo)
        cut = cutoffs(a, truth["train"])
        auc = [roc_auc_score(truth[part][:, k], b[:, k]) if truth[part][:, k].any() else None for k in range(len(KEYS))]
        report[" + ".join(combo)] = {"mean_auroc": round(float(np.mean([v for v in auc if v])), 3), "f1_cross_validated_train": round(float(f1(a >= cut, truth["train"])), 3),
            f"f1_{part}": round(float(f1(b >= cut, truth[part])), 3), "said": int((b >= cut).sum()), "true": int(truth[part].sum()),
            "auroc": {k: v and round(float(v), 3) for k, v in zip(KEYS, auc)}}
        if best is None or report[" + ".join(combo)]["f1_cross_validated_train"] > best[0]:  # chosen on training patients only
            best = (report[" + ".join(combo)]["f1_cross_validated_train"], " + ".join(combo), a, b, cut)
    _, chosen, a, b, cut = best
    report["chosen"] = chosen
    said = {i: [k for k, v in zip(KEYS, row) if v] for i, row in zip(ids[part], b >= cut)}
    folder = ROOT / "results" / "detector"; folder.mkdir(exist_ok=True)
    (folder / f"{part}.json").write_text(json.dumps(report, indent=1)); (folder / f"said_{part}.json").write_text(json.dumps(said))
    np.savez(folder / f"scores_{part}.npz", train=a, new=b, cut=cut)
    print("chosen:", chosen, report[chosen]["f1_" + part])

if __name__ == "__main__":
    main(*sys.argv[1:])
