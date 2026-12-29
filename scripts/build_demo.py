"""Writes web/data.js: the final saved AI reports for 24 locked-test patients drawn at random (results/demo_ids.json). Nothing runs live."""
import json, re
import xml.etree.ElementTree as ET
from radproof.data import ROOT
from radproof.findings import present
from radproof.mistakes import STATEMENTS
from radproof.second_look import load, priors

def original(uid):
    """The radiologist's report exactly as published (the licence allows no edits)."""
    root = ET.parse(ROOT / "data" / "raw" / "reports" / "ecgen-radiology" / f"{uid}.xml").getroot()
    text = {x.get("Label"): (x.text or "").strip() for x in root.iter("AbstractText")}
    return {"Findings": text["FINDINGS"], "Impression": text["IMPRESSION"]}

def main():
    read = lambda f: json.loads((ROOT / "results" / f).read_text(encoding="utf-8"))
    reports = sorted(read("test2/final_reports.json"), key=lambda x: x["id"])
    rows = list(zip(reports, load(read("test/checked_test.json"), reports, priors())))
    items = {x["id"]: x for x in json.loads((ROOT / "data" / "split.json").read_text(encoding="utf-8"))["test"]}
    flags, by_id = read("frozen.json")["website_flags"], {r[0]["id"]: r for r in rows}
    drawn = [by_id[i] for i in read("demo_ids.json")["ids"]]
    out = []
    for report, (written, true, answer) in drawn:
        item = items[report["id"]]
        uid, rest = item["image"].removeprefix("CXR").split("_", 1)
        lines = []
        for line in report["written"].splitlines():
            label, _, body = line.partition(": ") if re.match(r"(Findings|Impression): ", line) else ("", "", line)
            sentences = [{"text": s, "claims": [{"finding": k, "p": round(answer[k], 3), "doubt": answer[k] < flags["doubt"], "agrees": k in true}
                          for k in STATEMENTS if k in written & present(s)]} for s in re.split(r"(?<=\.)\s+", body.strip()) if s]
            if sentences: lines.append({"label": label, "sentences": sentences})
        out.append({"id": report["id"], "image": f"{uid}_{rest.removesuffix('.png')}.dcm.png", "lines": lines,
                    "suggest": [{"finding": k, "p": round(answer[k], 3), "agrees": k in true} for k in STATEMENTS if k not in written and answer[k] >= flags["suggest"]],
                    "radiologist": original(report["id"].removeprefix("CXR")), "missed": sorted(k for k in true - written if answer[k] < flags["suggest"])})
    (ROOT / "web" / "data.js").write_text("const PATIENTS = " + json.dumps(out, indent=1, ensure_ascii=False) + ";\n", encoding="utf-8")
    print("\n".join(x["image"] for x in out))

if __name__ == "__main__":
    main()
