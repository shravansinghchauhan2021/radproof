"""RadGraph fact lists for the guided writer's locked-test drafts (12 per patient from each checkpoint). Only drafts: the radiologists' test reports are not read here. CPU only."""
import json, pathlib, re, subprocess, sys, time
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "radgraph", "transformers>=4.50,<5"], check=True)
from radgraph import RadGraph

find = lambda name: json.loads(next(pathlib.Path("/kaggle/input").rglob(name)).read_text())
clean = lambda t: re.sub(r"[^\w.]*\b(findings|impression)\W*:\W*", " ", t, flags=re.I).strip() or "none"

texts = set()
done = set(find("facts.json"))  # already extracted earlier
drafts = [p for p in pathlib.Path("/kaggle/input").rglob("test_e*.json") if "guided-test" in str(p)]
assert len(drafts) == 2, drafts
for p in drafts:
    texts |= {clean(t) for x in json.loads(p.read_text()) for t in x["drafts"]}
texts -= done
texts, model, out, start = sorted(texts, key=len), RadGraph(model_type="radgraph-xl"), {}, time.time()
for i in range(0, len(texts), 32):
    part = texts[i:i + 32]
    notes = model(part)
    for j, t in enumerate(part):  # the same facts RadGraph's "partial" F1 compares
        out[t] = [[e["tokens"], e["label"], bool(e["relations"])] for e in notes[str(j)]["entities"].values()]
    if i % 320 == 0:
        print(i, "of", len(texts), round(time.time() - start), "s", flush=True)
pathlib.Path("/kaggle/working/facts_test_drafts.json").write_text(json.dumps(out))
print("done", len(out))
