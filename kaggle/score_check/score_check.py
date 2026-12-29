"""Checks the report scoring on answers we already know, before any model is scored with it. CPU only."""
import json, pathlib, random, subprocess, sys
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "radgraph", "rouge-score", "transformers>=4.50,<5"], check=True)
from radgraph import F1RadGraph
from rouge_score import rouge_scorer

split = json.loads(next(pathlib.Path("/kaggle/input").rglob("split.json")).read_text())["dev"]
split = random.Random(0).sample(split, 160)  # the file lists normal patients first, so never take a slice
is_normal = [x["labels"] == ["normal"] for x in split]
truth = [f"{x['findings']} {x['impression']}" for x in split]
normal = "The heart is normal in size. The lungs are clear. No pleural effusion or pneumothorax. No acute cardiopulmonary abnormality."
cases = {"same report": truth, "another patient's report": truth[1:] + truth[:1], "always 'normal'": [normal] * len(truth)}

radgraph = F1RadGraph(reward_level="all", model_type="radgraph-xl")
rouge = rouge_scorer.RougeScorer(["rougeL"])
result = {}
for name, written in cases.items():
    _, (simple, partial, complete), *_ = radgraph(hyps=written, refs=truth)
    lcs = [rouge.score(t, w)["rougeL"].fmeasure for t, w in zip(truth, written)]
    for group, keep in {"all": [True] * len(truth), "normal": is_normal, "abnormal": [not n for n in is_normal]}.items():
        mean = lambda v: round(float(sum(x for x, k in zip(v, keep) if k) / sum(keep)), 3)
        result[f"{name} | {group} ({sum(keep)})"] = {"radgraph_simple": mean(simple), "radgraph_partial": mean(partial), "radgraph_complete": mean(complete), "rougeL": mean(lcs)}
pathlib.Path("/kaggle/working/score_check.json").write_text(json.dumps(result, indent=1))
assert min(v for k, r in result.items() if k.startswith("same") for v in r.values()) > 0.99, "a perfect report must get a perfect score"
