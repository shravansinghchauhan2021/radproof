# RadProof

A chest X-ray report AI that is checked against the original model on every standard report score, plus a second AI that marks sentences to look at again.
Data: Indiana University Chest X-ray Collection (3,126 patients with a front view and a full report).

**Live demo:** https://radproof.onrender.com (saved results for 24 test patients; no AI runs on the page). **Research demo, not for medical use.**

## How it works

1. **Detect**: MedSigLIP turns each X-ray into features; one logistic regression per finding (11 findings) says which diseases are likely. Cut-offs come from cross-validation on training patients, made stricter for findings that caused false alarms.
2. **Write**: MedGemma 1.5 (4B), fine-tuned with QLoRA (4-bit, LoRA rank 16) on 2,169 training patients, writes the report. The detector's findings are added to its prompt.
3. **Choose**: 24 drafts per patient (12 from each of two checkpoints). Keep drafts that agree with the detector, then pick the one whose medical facts (RadGraph) agree most with the other drafts and similar training reports, with a bonus for covering the standard checklist and a penalty for extra findings.
4. **Check**: a separate checker trained on planted mistakes scores each disease sentence and flags doubtful ones on the demo.

Training and scoring ran on Kaggle's free 2 x T4 GPUs.

## Results

**638 locked test patients, settings frozen on practice patients first (`results/frozen_round2.json`)**

| Score (0 to 1, higher is better) | Original MedGemma 1.5 | RadProof |
|---|---|---|
| GREEN | 0.586 | **0.604** |
| RadGraph F1 | 0.323 | **0.331** |
| CheXbert F1, 14 findings | 0.489 | **0.517** |
| CheXbert F1, 5 findings | 0.458 | **0.488** |
| ROUGE-L | 0.288 | **0.310** |
| Finding F1 (diseases found vs radiologist) | 0.301 | **0.425** |

- Likely range (95%, paired bootstrap) of the gain: GREEN +0.003 to +0.032; RadGraph F1 -0.003 to +0.019, so RadGraph may be no better.
- GREEN errors on 638 patients: false findings 394 -> 349, missed findings 1,134 -> 1,063.
- Checker: AUROC 0.77 on planted mistakes (untrained MedSigLIP: 0.64), 0.65 on the writer's real disease claims, and it can't tell left from right (0.51).

**Honest notes**

- This is the second locked-test run. The first (27 Dec 2026, an earlier writer) did not beat the original model; both are kept in `results/`.
- It still misses most diseases: 151 found, 260 missed, 146 not in the radiologist's report.
- With this writer, adding the checker's suggestions lowers the finding score slightly (0.427 to 0.413), so the checker is a prompt to look again, not a fix.

## Code

- `src/radproof/`: data split and cleaning, findings, detector, draft choice, checker data, scoring helpers. `scripts/final_choice.py` is the locked rule.
- `kaggle/`: the GPU and CPU jobs (training, drafts, RadGraph facts, GREEN, scoring), each run as a private Kaggle notebook.
- `web/`: the static demo. `pytest` runs the unit tests.

Model weights, the cleaned dataset and access keys are not in this repository.

## Data and licences

X-rays and reports: Indiana University Chest X-ray Collection, Open-i, U.S. National Library of Medicine (Demner-Fushman et al., 2016), CC BY-NC-ND 4.0, shown unedited for non-commercial research. Models: MedGemma and MedSigLIP under Google's Health AI Developer Foundations terms; GREEN-RadLlama2-7b and RadGraph from Stanford AIMI.
