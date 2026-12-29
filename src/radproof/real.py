"""Sentences the report AI really wrote, marked right or wrong against the radiologist's report. This is the checker's real job.
"There is X" is right only if the radiologist states X. "No X" is wrong only if the radiologist states X. Also makes one question per
patient and finding ("There is X."), to see whether the checker can spot findings the report missed."""
import json
from radproof.data import ROOT, sentences
from radproof.findings import present
from radproof.mistakes import STATEMENTS, mentions

def rows_for(reports, writer):
    out = []
    for x in reports:
        truth = present(x["radiologist"])
        text = x["written"].replace("Findings:", " ").replace("Impression:", " ")
        for s in dict.fromkeys(sentences(text)):
            claims = mentions(s)
            if claims:
                wrong = any((k not in truth) if says else (k in truth) for k, says in claims.items())
                out.append({"id": x["id"], "sentence": s, "label": int(not wrong), "kind": "says present" if any(claims.values()) else "says absent", "writer": writer})
    return out

def questions(reports):
    return [{"id": x["id"], "sentence": f"There is {words}.", "label": int(k in present(x["radiologist"])), "kind": "question", "finding": k, "writer": "none"}
            for x in reports for k, words in STATEMENTS.items()]

if __name__ == "__main__":
    load = lambda f: json.loads((ROOT / "results" / f).read_text(encoding="utf-8"))
    tuned, untuned = load("reports_balanced/dev_epoch2.json"), load("reports/dev_untuned.json")
    rows = rows_for(tuned, "balanced round 2") + rows_for(untuned, "untuned") + questions(tuned)
    (ROOT / "data" / "kaggle_split" / "sentences_real_dev.json").write_text(json.dumps(rows), encoding="utf-8")
    for w in ("balanced round 2", "untuned", "none"):
        for kind in ("says present", "says absent", "question"):
            part = [r["label"] for r in rows if r["writer"] == w and r["kind"] == kind]
            if part: print(w, "|", kind, "|", len(part), "sentences,", part.count(0), "wrong")
