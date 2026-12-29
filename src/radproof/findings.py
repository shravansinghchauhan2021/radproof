"""Did the report find the disease? Compares the findings a report states as present with the radiologist's report.
A report that always says "normal" scores 0 here, unlike on RadGraph F1 or ROUGE-L."""
import json, sys
from radproof.data import ROOT
from radproof.mistakes import mentions

NORMAL = "The heart is normal in size. The lungs are clear. No pleural effusion or pneumothorax. No acute cardiopulmonary abnormality."
present = lambda text: {k for k, v in mentions(text).items() if v}

def score(pairs):
    """pairs: (written, radiologist). Counts every finding over every patient."""
    pairs = [(present(w), present(r)) for w, r in pairs]
    hit = sum(len(w & r) for w, r in pairs)
    said, real = sum(len(w) for w, _ in pairs), sum(len(r) for _, r in pairs)
    return {"found": hit, "missed": real - hit, "invented": said - hit, "sensitivity": round(hit / real, 3) if real else None,
            "precision": round(hit / said, 3) if said else None, "f1": round(2 * hit / (said + real), 3) if said + real else None}

if __name__ == "__main__":
    rows = {n: json.loads((ROOT / "results" / "reports" / f"dev_{n}.json").read_text(encoding="utf-8")) for n in ("untuned", "tuned")}
    result = {"always 'normal'": score([(NORMAL, x["radiologist"]) for x in rows["tuned"]]),
              **{n: score([(x["written"], x["radiologist"]) for x in r]) for n, r in rows.items()}}
    (ROOT / "results" / "reports" / "findings.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(json.dumps(result, indent=1))
