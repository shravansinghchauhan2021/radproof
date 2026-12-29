"""Trains the sentence checker: X-ray features + one sentence -> supported or not. CPU only.
Reports DEV scores only; the locked test split is not read here. Two controls: the same model without the X-ray, and MedSigLIP without training."""
import json, pathlib, random, time
import numpy as np, torch
from sklearn.metrics import roc_auc_score
from torch import nn
from transformers import AutoModel, AutoTokenizer

find = lambda name: next(pathlib.Path("/kaggle/input").rglob(name))
rows = {p: json.loads(find(f"sentences_{p}.json").read_text()) for p in ("train", "dev")}
where = {id: i for i, id in enumerate(json.loads(find("ids.json").read_text()))}
patches = torch.from_numpy(np.load(find("patches.npy"), mmap_mode="r").copy())
pooled = torch.from_numpy(np.load(find("pooled.npy"))).float()

# 1. Sentence features, once per different sentence
texts = sorted({r["sentence"] for part in rows.values() for r in part})
row_of = {t: i for i, t in enumerate(texts)}
path = find("medsiglip-448")
tokenizer, full = AutoTokenizer.from_pretrained(path), AutoModel.from_pretrained(path, dtype=torch.float32).eval()
tokens = torch.zeros(len(texts), 48, full.config.text_config.hidden_size, dtype=torch.half)
mask, sentence, start = torch.zeros(len(texts), 48, dtype=torch.bool), [], time.time()
with torch.inference_mode():
    for i in range(0, len(texts), 64):
        batch = [t.lower() for t in texts[i:i + 64]]
        ids = tokenizer(batch, padding="max_length", max_length=64, truncation=True, return_tensors="pt")["input_ids"]
        out = full.text_model(input_ids=ids)
        lengths = [min(48, len(tokenizer(t, truncation=True, max_length=64)["input_ids"])) for t in batch]
        tokens[i:i + 64] = out.last_hidden_state[:, :48].half()
        for j, n in enumerate(lengths):
            mask[i + j, :n] = True
        sentence.append(out.pooler_output)
        if i % 1920 == 0:
            print("sentences", i, "of", len(texts), round(time.time() - start), "s", flush=True)
sentence = torch.cat(sentence)

class Checker(nn.Module):
    def __init__(self, image_dim, text_dim, d=256):
        super().__init__()
        self.image, self.text = nn.Sequential(nn.LayerNorm(image_dim), nn.Linear(image_dim, d)), nn.Sequential(nn.LayerNorm(text_dim), nn.Linear(text_dim, d))
        self.position = nn.Parameter(torch.randn(256, d) * 0.02)
        self.layers = nn.TransformerDecoder(nn.TransformerDecoderLayer(d, 4, 512, dropout=0.2, batch_first=True, norm_first=True), 2)
        self.out = nn.Sequential(nn.LayerNorm(d), nn.Dropout(0.2), nn.Linear(d, 1))
    def forward(self, image, text, mask):
        h = self.layers(self.text(text), self.image(image) + self.position, tgt_key_padding_mask=~mask)
        return self.out((h * mask[..., None]).sum(1) / mask.sum(1, keepdim=True)).squeeze(-1)

def batch_of(items, use_image):
    t = torch.tensor([row_of[r["sentence"]] for r in items])
    image = patches[torch.tensor([where[r["id"]] for r in items])].float()
    return image if use_image else torch.zeros_like(image), tokens[t].float(), mask[t]

def predict(model, items, use_image):
    model.eval()
    with torch.inference_mode():
        return torch.cat([model(*batch_of(items[i:i + 128], use_image)) for i in range(0, len(items), 128)]).numpy()

planted = [r for r in rows["dev"] if r["kind"] != "real"]
def scores(values):
    result = {}
    for kind in ("all planted", "presence", "borrowed", "side"):
        keep = [i for i, r in enumerate(planted) if kind in ("all planted", r["kind"])]
        result[kind] = round(float(roc_auc_score([planted[i]["label"] for i in keep], [values[i] for i in keep])), 3)
    return result

def train(use_image, seed, epochs=8):
    torch.manual_seed(seed); rng = random.Random(seed)
    model = Checker(patches.shape[-1], tokens.shape[-1])
    optimizer = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=0.05)
    hard, real = [r for r in rows["train"] if r["kind"] != "real"], [r for r in rows["train"] if r["kind"] == "real"]
    best = (0, None, None)
    for epoch in range(epochs):
        items = hard + rng.sample(real, 1500); rng.shuffle(items); model.train(); total = 0
        for i in range(0, len(items), 64):
            b = items[i:i + 64]
            loss = nn.functional.binary_cross_entropy_with_logits(model(*batch_of(b, use_image)), torch.tensor([float(r["label"]) for r in b]))
            optimizer.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(model.parameters(), 1.0); optimizer.step(); total += loss.item() * len(b)
        result = scores(predict(model, planted, use_image))
        print("image" if use_image else "no image", "seed", seed, "epoch", epoch, round(total / len(items), 3), result, round(time.time() - start), "s", flush=True)
        if result["all planted"] > best[0]:
            best = (result["all planted"], result, {k: v.clone() for k, v in model.state_dict().items()})
    return best[1], best[2]

norm = nn.functional.normalize
similarity = [float(norm(pooled[where[r["id"]]], dim=0) @ norm(sentence[row_of[r["sentence"]]], dim=0)) for r in planted]
report = {"untrained MedSigLIP": scores(similarity), "sentence only, no X-ray": train(False, 0)[0]}
print(report, flush=True)
for seed in (0, 1, 2):
    report[f"checker seed {seed}"], weights = train(True, seed)
    torch.save(weights, f"/kaggle/working/checker_{seed}.pt")
pathlib.Path("/kaggle/working/checker_dev.json").write_text(json.dumps(report, indent=1))
print(json.dumps(report, indent=1))
