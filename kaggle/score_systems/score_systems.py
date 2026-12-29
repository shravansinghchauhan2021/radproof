"""Scores several report writers on the same patients with the planned report metrics: RadGraph F1 (partial), CheXbert F1 (14 and 5 findings,
micro average) and ROUGE-L. Input: systems.json = {"part": "dev" or "test", "systems": {name: {id: text}}}. CPU only."""
import json, pathlib, re, subprocess, sys
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "radgraph", "f1chexbert", "rouge-score", "transformers>=4.50,<5"], check=True)
import os, shutil
from huggingface_hub import hf_hub_download
from appdirs import user_cache_dir
os.makedirs(user_cache_dir("chexbert"), exist_ok=True)  # the package's own download call fails on newer huggingface_hub; same file, same source
shutil.copy(hf_hub_download("StanfordAIMI/RRG_scorers", "chexbert.pth"), os.path.join(user_cache_dir("chexbert"), "chexbert.pth"))
from f1chexbert import F1CheXbert
from radgraph import F1RadGraph
from rouge_score import rouge_scorer

find = lambda name: json.loads(next(pathlib.Path("/kaggle/input").rglob(name)).read_text())
clean = lambda t: re.sub(r"[^\w.]*\b(findings|impression)\W*:\W*", " ", t, flags=re.I).strip() or "none"
job = find("systems.json")
people = {x["id"]: x for x in find("split.json")[job["part"]]}
ids = sorted(people)
truth = [f"{people[i]['findings']} {people[i]['impression']}" for i in ids]
radgraph, chexbert, rouge, out = F1RadGraph(reward_level="all", model_type="radgraph-xl"), F1CheXbert(), rouge_scorer.RougeScorer(["rougeL"]), {}
for name, texts in job["systems"].items():
    assert set(texts) == set(ids), name
    written = [clean(texts[i]) for i in ids]
    _, (_, partial, _), *_ = radgraph(hyps=written, refs=truth)
    _, _, report14, report5 = chexbert(hyps=written, refs=truth)
    out[name] = {"radgraph_f1": round(float(sum(partial) / len(ids)), 4), "chexbert_f1_14": round(report14["micro avg"]["f1-score"], 4),
                 "chexbert_f1_5": round(report5["micro avg"]["f1-score"], 4), "rougeL": round(sum(rouge.score(t, w)["rougeL"].fmeasure for t, w in zip(truth, written)) / len(ids), 4),
                 "each_radgraph": {i: round(float(p), 4) for i, p in zip(ids, partial)}}
    print(name, {k: v for k, v in out[name].items() if k != "each_radgraph"}, flush=True)
pathlib.Path("/kaggle/working/scores.json").write_text(json.dumps(out))
