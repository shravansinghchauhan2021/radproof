"""Reads the Indiana University reports, cleans them and makes the fixed split. One study per patient, so splitting studies splits patients."""
import csv, json, pathlib, random, re
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).parents[2]
SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9])")

def sentences(text):
    return [s.strip() for s in SENTENCE.split(text) if re.search(r"[A-Za-z]{2}", s)]

def clean(text):
    """The source hides names and some ordinary words as XXXX. Restore the safe case, drop the rest."""
    text = re.sub(r"\bx-?\s?XXXX\b", "x-ray", text or "", flags=re.I)
    text = re.sub(r"\bXXXX\b", "", text)
    text = re.sub(r"(^|\s)\d+\.\s+(?=[A-Z])", " ", text)  # list numbers: "1. No effusion."
    return re.sub(r"\s+([.,;])", r"\1", re.sub(r"\s+", " ", text)).strip()

def without_hidden_words(text):
    """For training targets: leave out sentences that lost a word, so the model does not learn broken grammar."""
    return clean(" ".join(s for s in sentences(re.sub(r"\bx-?\s?XXXX\b", "x-ray", text or "", flags=re.I)) if "XXXX" not in s))

def studies(raw):
    frontal = {}
    for r in csv.DictReader(open(raw / "indiana_projections.csv", encoding="utf-8")):
        if r["projection"] == "Frontal":
            frontal.setdefault(r["uid"], f"CXR{r['filename'].removesuffix('.dcm.png')}")
    for f in sorted((raw / "reports" / "ecgen-radiology").glob("*.xml"), key=lambda p: int(p.stem)):
        root = ET.parse(f).getroot()
        text = {x.get("Label"): x.text or "" for x in root.iter("AbstractText")}
        images = {p.get("id") for p in root.iter("parentImage")}
        image = frontal.get(f.stem)
        if image in images and clean(text["FINDINGS"]) and clean(text["IMPRESSION"]):
            yield {"id": f"CXR{f.stem}", "image": f"{image}.png", "indication": clean(text["INDICATION"]),
                   "findings": clean(text["FINDINGS"]), "impression": clean(text["IMPRESSION"]),
                   "train_findings": without_hidden_words(text["FINDINGS"]), "train_impression": without_hidden_words(text["IMPRESSION"]),
                   "labels": [m.text.strip() for m in root.iter("major")]}

def split(items, seed=7):
    """70% train, 10% dev, 20% locked test, with the same share of normal studies in each."""
    out, rng = {"train": [], "dev": [], "test": []}, random.Random(seed)
    for normal in (True, False):
        group = [x for x in items if (x["labels"] == ["normal"]) == normal]
        rng.shuffle(group)
        a, b = round(len(group) * .7), round(len(group) * .8)
        out["train"] += group[:a]; out["dev"] += group[a:b]; out["test"] += group[b:]
    out["train"] = [x for x in out["train"] if x["train_findings"] and x["train_impression"]]
    return out

if __name__ == "__main__":
    data = split(list(studies(ROOT / "data" / "raw")))
    (ROOT / "data" / "split.json").write_text(json.dumps(data), encoding="utf-8")
    for k, v in data.items():
        print(k, len(v), "normal", f"{sum(x['labels'] == ['normal'] for x in v) / len(v):.0%}")
