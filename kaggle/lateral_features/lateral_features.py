"""MedSigLIP features of the side-view X-ray, for patients who have one. CPU only."""
import csv, json, pathlib, time
import numpy as np, torch
from PIL import Image
from transformers import AutoImageProcessor, AutoModel

find = lambda name: next(pathlib.Path("/kaggle/input").rglob(name))
split = json.loads(find("split.json").read_text())
images, side = find("images_normalized"), {}
for r in csv.DictReader(open(find("indiana_projections.csv"))):
    if r["projection"] == "Lateral":
        side.setdefault("CXR" + r["uid"], r["filename"])
ids = [x["id"] for part in ("train", "dev", "test") for x in split[part] if x["id"] in side]
path = find("medsiglip-448")
processor = AutoImageProcessor.from_pretrained(path)
model = AutoModel.from_pretrained(path, dtype=torch.float32).vision_model.eval()
pooled, start = [], time.time()
with torch.inference_mode():
    for i in range(0, len(ids), 8):
        batch = [Image.open(images / side[k]).convert("RGB") for k in ids[i:i + 8]]
        pooled.append(model(processor(images=batch, return_tensors="pt")["pixel_values"]).pooler_output.half().numpy())
        if i % 160 == 0:
            print(i, "of", len(ids), round(time.time() - start), "s", flush=True)
np.save("/kaggle/working/lateral.npy", np.concatenate(pooled))
pathlib.Path("/kaggle/working/lateral_ids.json").write_text(json.dumps(ids))
print("done", np.concatenate(pooled).shape)
