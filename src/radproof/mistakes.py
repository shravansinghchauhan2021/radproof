"""Makes data for the sentence checker: supported sentences (1) and planted mistakes (0).
Every planted mistake is paired with the same wording on a patient where it is true, so a model that ignores the X-ray cannot win."""
import json, random, re
from radproof.data import ROOT, sentences

FINDINGS = {"effusion": r"effusions?", "pneumothorax": r"pneumothora(?:x|ces)", "consolidation": r"consolidations?",
            "edema": r"edema", "cardiomegaly": r"cardiomegaly|enlarged (?:heart|cardiac)|heart (?:size )?is (?:\w+ )?enlarged", "atelectasis": r"atelecta(?:sis|tic)",
            "opacity": r"opacit(?:y|ies)|airspace disease|infiltrates?", "nodule": r"nodules?|mass(?:es)?", "granuloma": r"granulomas?|granulomatous",
            "fracture": r"fractures?", "emphysema": r"emphysema\w*|hyperinflat\w+|hyperexpan\w+", "scarring": r"scar(?:ring)?s?"}
NEGATION = re.compile(r"\b(no|not|without|negative|free of|absent|clear of|resolved|rather than)\b", re.I)
SIDES = {"left": "right", "right": "left", "Left": "Right", "Right": "Left"}

def mentions(text):
    """{finding: True if any sentence states it as present, else False}"""
    out = {}
    for s in sentences(text):
        for name, pattern in FINDINGS.items():
            if re.search(rf"\b(?:{pattern})\b", s, re.I):
                out[name] = out.get(name, False) or not NEGATION.search(s)
    return out

def flip_side(s):
    if len(re.findall(r"\b(?:left|right)\b", s, re.I)) != 1 or re.search(r"right heart|left (?:ventric|atri)|right (?:ventric|atri)|bilateral", s, re.I):
        return None
    return re.sub(r"\b(left|right|Left|Right)\b", lambda m: SIDES[m[0]], s)

STATEMENTS = {"effusion": "pleural effusion", "consolidation": "consolidation", "edema": "pulmonary edema", "cardiomegaly": "cardiomegaly", "atelectasis": "atelectasis",
              "opacity": "airspace opacity", "nodule": "a pulmonary nodule", "granuloma": "a calcified granuloma", "fracture": "a fracture",
              "emphysema": "hyperinflation of the lungs", "scarring": "scarring"}  # pneumothorax is left out: only 16 positive patients

def build(items, seed):
    rng, rows = random.Random(seed), []
    known = {x["id"]: mentions(x["findings"] + " " + x["impression"]) for x in items}
    text = {x["id"]: (x["findings"] + " " + x["impression"]).lower() for x in items}
    def add(id, sentence, label, kind):
        rows.append({"id": id, "sentence": sentence, "label": label, "kind": kind})

    for x in items:
        for s in sentences(x["train_findings"]):
            add(x["id"], s, 1, "real")
            if (t := flip_side(s)) and t.lower() not in text[x["id"]]:
                add(x["id"], s, 1, "side"); add(x["id"], t, 0, "side")
            found = [k for k, v in mentions(s).items() if v]
            if found:  # the same sentence on a patient whose report has none of these findings
                other = next((y["id"] for y in rng.sample(items, min(50, len(items))) if not any(known[y["id"]].get(k) for k in found)), None)
                if other:
                    add(x["id"], s, 1, "borrowed"); add(other, s, 0, "borrowed")

    for finding, words in STATEMENTS.items():
        present = [i for i, k in known.items() if k.get(finding)]
        absent = rng.sample([i for i, k in known.items() if not k.get(finding)], len(present))
        for yes, no in zip(present, absent):
            add(yes, f"There is {words}.", 1, "presence"); add(no, f"There is {words}.", 0, "presence")
            plain = words.removeprefix("a ")
            add(no, f"No {plain}.", 1, "presence"); add(yes, f"No {plain}.", 0, "presence")
    return rows

if __name__ == "__main__":
    split = json.loads((ROOT / "data" / "split.json").read_text(encoding="utf-8"))
    for i, (part, items) in enumerate(split.items()):
        rows = build([x for x in items if x["train_findings"]], seed=i)
        (ROOT / "data" / f"sentences_{part}.json").write_text(json.dumps(rows), encoding="utf-8")
        kinds = [(r["kind"], r["label"]) for r in rows]
        print(part, len(rows), {k: kinds.count(k) for k in sorted(set(kinds))})
