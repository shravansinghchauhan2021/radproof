"""The detector's findings, as words for the writer's prompt. Training patients get the findings of their own report, practice patients the detector's."""
import json, sys
from radproof.data import ROOT
from radproof.findings import present
from radproof.mistakes import STATEMENTS

def words(found):
    return ", ".join(STATEMENTS[k].removeprefix("a ") for k in STATEMENTS if k in found) or "no disease"

def main(dev_file=None):
    split = json.loads((ROOT / "data" / "split.json").read_text(encoding="utf-8"))
    out = {x["id"]: words(present(f"{x['train_findings']} {x['train_impression']}")) for x in split["train"]}
    seen = json.loads((ROOT / dev_file).read_text(encoding="utf-8")) if dev_file else {}  # without a file: a placeholder for rehearsals only
    out |= {x["id"]: words(seen.get(x["id"], [])) for x in split["dev"]}
    (ROOT / "data" / "kaggle_split" / "hints.json").write_text(json.dumps(out), encoding="utf-8")
    print(len(out), "hints;", sum(v != "no disease" for v in out.values()), "with a finding;", sum(out[x["id"]] != "no disease" for x in split["dev"]), "of them practice patients")

if __name__ == "__main__":
    main(*sys.argv[1:])
