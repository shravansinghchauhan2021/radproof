"""Scores the practice reports written before and after fine-tuning, next to a report that always says 'normal'. CPU only."""
import json, pathlib, re, subprocess, sys
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "radgraph", "rouge-score", "transformers>=4.50,<5"], check=True)
from radgraph import F1RadGraph
from rouge_score import rouge_scorer

find = lambda name: json.loads(next(pathlib.Path("/kaggle/input").rglob(name)).read_text())
people = {x["id"]: x for x in find("split.json")["dev"]}
ids = sorted(people)
truth = [f"{people[i]['findings']} {people[i]['impression']}" for i in ids]
is_normal = [people[i]["labels"] == ["normal"] for i in ids]
NORMAL = "The heart is normal in size. The lungs are clear. No pleural effusion or pneumothorax. No acute cardiopulmonary abnormality."
cases = {"always 'normal'": [NORMAL] * len(ids)}
for name, file in (("untuned", "dev_untuned"), ("first training", "dev_tuned"), ("balanced round 2", "dev_epoch2")):
    written = {x["id"]: re.sub(r"[^\w.]*\b(findings|impression)\W*:\W*", " ", x["written"], flags=re.I).strip() for x in find(f"{file}.json")}
    assert set(written) == set(ids), "every practice patient needs a report"
    cases[name] = [written[i] or "none" for i in ids]

radgraph = F1RadGraph(reward_level="all", model_type="radgraph-xl")
rouge = rouge_scorer.RougeScorer(["rougeL"])
summary, each = {}, {}
for name, written in cases.items():
    _, (_, partial, _), *_ = radgraph(hyps=written, refs=truth)
    lcs = [rouge.score(t, w)["rougeL"].fmeasure for t, w in zip(truth, written)]
    each[name] = {i: [round(float(p), 4), round(l, 4)] for i, p, l in zip(ids, partial, lcs)}
    for group, keep in {"all": [True] * len(ids), "normal": is_normal, "abnormal": [not n for n in is_normal]}.items():
        mean = lambda v: round(float(sum(x for x, k in zip(v, keep) if k) / sum(keep)), 3)
        summary[f"{name} | {group} ({sum(keep)})"] = {"radgraph_partial": mean(partial), "rougeL": mean(lcs)}
pathlib.Path("/kaggle/working/report_scores.json").write_text(json.dumps({"summary": summary, "each": each}, indent=1))
print(json.dumps(summary, indent=1))
