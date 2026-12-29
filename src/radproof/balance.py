"""How often to show each training patient. Patients with a finding get a weight, higher for rarer findings; the rest are left out of the file."""
import collections, json
from radproof.data import ROOT
from radproof.findings import present

def weights(items):
    found = {x["id"]: present(f"{x['train_findings']} {x['train_impression']}") for x in items}
    count = collections.Counter(k for f in found.values() for k in f)
    return {i: round(max(count[k] ** -0.5 for k in f), 4) for i, f in found.items() if f}

if __name__ == "__main__":
    train = json.loads((ROOT / "data" / "split.json").read_text(encoding="utf-8"))["train"]
    w = weights(train)
    (ROOT / "data" / "kaggle_split" / "finding_weights.json").write_text(json.dumps(w), encoding="utf-8")
    print(len(w), "of", len(train), "patients have a finding; weights", min(w.values()), "to", max(w.values()))
