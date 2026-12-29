"""Features from four chest X-ray models trained on other hospitals' data (MIMIC, CheXpert, PadChest, NIH). CPU only.
The library's "all" weights are avoided on purpose: they were trained on OpenI, which is our dataset, so our test patients would leak in."""
import json, pathlib, subprocess, sys, time
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "torchxrayvision"], check=True)
import numpy as np, torch, torchxrayvision as xrv
from PIL import Image

find = lambda name: next(pathlib.Path("/kaggle/input").rglob(name))
split = json.loads(find("split.json").read_text())
items = [x for part in ("train", "dev", "test") for x in split[part]]
images = find("images_normalized")
names = ["mimic_ch", "chex", "pc", "nih"]
models = [xrv.models.DenseNet(weights=f"densenet121-res224-{n}").eval() for n in names]
crop, resize = xrv.datasets.XRayCenterCrop(), xrv.datasets.XRayResizer(224)

def load(item):
    uid, rest = item["image"].removeprefix("CXR").split("_", 1)
    a = np.asarray(Image.open(images / f"{uid}_{rest.removesuffix('.png')}.dcm.png").convert("L")).astype(np.float32)
    return resize(crop(xrv.datasets.normalize(a, 255)[None]))

rows, start = [], time.time()
with torch.inference_mode():
    for i in range(0, len(items), 16):
        x = torch.from_numpy(np.stack([load(t) for t in items[i:i + 16]])).float()
        rows.append(np.concatenate([m.features2(x).numpy() for m in models], 1).astype(np.float16))
        if i % 320 == 0:
            print(i, "of", len(items), rows[-1].shape, round(time.time() - start), "s", flush=True)
np.save("/kaggle/working/other.npy", np.concatenate(rows))
pathlib.Path("/kaggle/working/other_ids.json").write_text(json.dumps([x["id"] for x in items]))
print("done", names, np.concatenate(rows).shape)
