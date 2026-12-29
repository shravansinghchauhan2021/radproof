"""Turns every X-ray into MedSigLIP features once, so the sentence checker can be trained quickly afterwards. CPU only."""
import json, pathlib, time
import numpy as np, torch
from PIL import Image
from transformers import AutoImageProcessor, AutoModel

find = lambda name: next(pathlib.Path("/kaggle/input").rglob(name))
split = json.loads(find("split.json").read_text())
items = [x for part in ("train", "dev", "test") for x in split[part]]
images = find("images_normalized")
path = find("medsiglip-448")
processor = AutoImageProcessor.from_pretrained(path)
model = AutoModel.from_pretrained(path, dtype=torch.float32).vision_model.eval()

def load(item):
    uid, rest = item["image"].removeprefix("CXR").split("_", 1)
    return Image.open(images / f"{uid}_{rest.removesuffix('.png')}.dcm.png").convert("RGB")

pooled, patches, start = [], [], time.time()
with torch.inference_mode():
    for i in range(0, len(items), 8):
        out = model(processor(images=[load(x) for x in items[i:i + 8]], return_tensors="pt")["pixel_values"])
        pooled.append(out.pooler_output.half().numpy())
        n = out.last_hidden_state.shape[0]
        grid = out.last_hidden_state.transpose(1, 2).reshape(n, -1, 32, 32)
        patches.append(torch.nn.functional.avg_pool2d(grid, 2).flatten(2).transpose(1, 2).half().numpy())  # 16x16 regions
        if i % 160 == 0:
            print(i, "of", len(items), round(time.time() - start), "s", flush=True)
np.save("/kaggle/working/pooled.npy", np.concatenate(pooled))
np.save("/kaggle/working/patches.npy", np.concatenate(patches))
pathlib.Path("/kaggle/working/ids.json").write_text(json.dumps([x["id"] for x in items]))
print("done", np.concatenate(pooled).shape)
