"""Turns training and practice reports, and the practice drafts, into RadGraph fact lists. Test-patient reports are left out on purpose. CPU only."""
import json, pathlib, re, subprocess, sys, time
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "radgraph", "transformers>=4.50,<5"], check=True)
from radgraph import RadGraph

find = lambda name: json.loads(next(pathlib.Path("/kaggle/input").rglob(name)).read_text())
clean = lambda t: re.sub(r"[^\w.]*\b(findings|impression)\W*:\W*", " ", t, flags=re.I).strip() or "none"
split = find("split.json")
texts = {f"{x['findings']} {x['impression']}" for p in ("train", "dev") for x in split[p]} | {f"{x['train_findings']} {x['train_impression']}" for x in split["train"]}
for f in ("dev_untuned", "dev_tuned", "dev_epoch1", "dev_epoch2", "dev_epoch3"):
    texts |= {clean(x["written"]) for x in find(f + ".json")}
texts, model, out, start = sorted(texts, key=len), RadGraph(model_type="radgraph-xl"), {}, time.time()
for i in range(0, len(texts), 32):
    part = texts[i:i + 32]
    notes = model(part)
    for j, t in enumerate(part):  # the same facts RadGraph's "partial" F1 compares
        out[t] = [[e["tokens"], e["label"], bool(e["relations"])] for e in notes[str(j)]["entities"].values()]
    if i % 320 == 0:
        print(i, "of", len(texts), round(time.time() - start), "s", flush=True)
pathlib.Path("/kaggle/working/facts.json").write_text(json.dumps(out))
print("done", len(out))
