"""How well the checker does on the report AI's real sentences, and what happens if doubtful "disease present" sentences are flagged."""
import json
from radproof.data import ROOT

def auroc(rows):
    """Chance that a right sentence scores higher than a wrong one. 0.5 is guessing."""
    good, bad = [r["score"] for r in rows if r["label"]], [r["score"] for r in rows if not r["label"]]
    return round(sum((g > b) + 0.5 * (g == b) for g in good for b in bad) / (len(good) * len(bad)), 3) if good and bad else None

if __name__ == "__main__":
    rows = json.loads((ROOT / "results" / "checker_real" / "checked_real_dev.json").read_text(encoding="utf-8"))
    for w in ("balanced round 2", "untuned"):
        for kind in ("says present", "says absent"):
            part = [r for r in rows if r["writer"] == w and r["kind"] == kind]
            print(w, "|", kind, "| right", sum(r["label"] for r in part), "wrong", sum(not r["label"] for r in part), "| AUROC", auroc(part))
        part = [r for r in rows if r["writer"] == w and r["kind"] == "says present"]
        for cut in (0.3, 0.4, 0.5, 0.6):
            print("   flag below", cut, ": wrong caught", sum(not r["label"] and r["score"] < cut for r in part), "| right flagged by mistake", sum(r["label"] and r["score"] < cut for r in part))
    questions = [r for r in rows if r["kind"] == "question"]
    print("questions, by finding:", {f: (auroc([r for r in questions if r["finding"] == f]), sum(r["label"] for r in questions if r["finding"] == f)) for f in dict.fromkeys(r["finding"] for r in questions)})
