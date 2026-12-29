"""Runs the trained checkers on the locked test patients: planted mistakes, and one question per finding. Nothing is trained or chosen. CPU only."""
import json, pathlib, time
import numpy as np, torch
from torch import nn
from transformers import AutoModel, AutoTokenizer

find = lambda name: next(pathlib.Path("/kaggle/input").rglob(name))
rows = {"real": json.loads(find("sentences_final_test.json").read_text())}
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

together = 0
for seed in range(3):
    model = Checker(patches.shape[-1], tokens.shape[-1])
    model.load_state_dict(torch.load(find(f"checker_{seed}.pt"), map_location="cpu"))
    together = together + 1 / (1 + np.exp(-predict(model, rows["real"], True))) / 3
for r, v in zip(rows["real"], together):
    r["score"] = round(float(v), 4)
    r["similarity"] = round(float(nn.functional.cosine_similarity(pooled[where[r["id"]]], sentence[row_of[r["sentence"]]], dim=0)), 5)
pathlib.Path("/kaggle/working/checked_test.json").write_text(json.dumps(rows["real"]))
print("done", len(rows["real"]))
