"""Small trial: can MedGemma 1.5 4B be QLoRA-tuned on a free T4? Tries both number formats, one per GPU, for 50 steps each."""
import json, os, pathlib, subprocess, sys, time

STEPS, ACCUMULATE = 50, 4
PROMPT = "You are a radiologist. Write the findings and impression for this frontal chest X-ray."

def find(name):
    return next(pathlib.Path("/kaggle/input").rglob(name))

def main():
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "bitsandbytes", "peft"], check=True)
    jobs = [subprocess.Popen([sys.executable, __file__, dtype], env={**os.environ, "CUDA_VISIBLE_DEVICES": str(i)})
            for i, dtype in enumerate(("float16", "bfloat16"))]
    print("exit codes", [j.wait() for j in jobs])
    for f in sorted(pathlib.Path("/kaggle/working").glob("trial_*.json")):
        print(f.read_text())

def example(processor, item, image):
    """One training example. Labels are -100 on the prompt, so loss is counted on the report only."""
    user = {"role": "user", "content": [{"type": "image", "image": image}, {"type": "text", "text": PROMPT}]}
    report = f"Findings: {item['train_findings']}\nImpression: {item['train_impression']}"
    options = dict(tokenize=True, return_dict=True, return_tensors="pt")
    prompt = processor.apply_chat_template([user], add_generation_prompt=True, **options)
    full = processor.apply_chat_template([user, {"role": "assistant", "content": [{"type": "text", "text": report}]}], **options)
    n = prompt["input_ids"].shape[1]
    assert (full["input_ids"][:, :n] == prompt["input_ids"]).all(), "prompt is not a prefix of the full example"
    full["labels"] = full["input_ids"].clone()
    full["labels"][:, :n] = -100
    return full

def train(name):
    import torch
    from peft import LoraConfig, get_peft_model
    from PIL import Image
    from transformers import AutoModelForImageTextToText, AutoProcessor, BitsAndBytesConfig

    dtype = getattr(torch, name)
    path = find("medgemma-1.5-4b-it")
    processor = AutoProcessor.from_pretrained(path)
    model = AutoModelForImageTextToText.from_pretrained(
        path, dtype=dtype, device_map={"": 0}, attn_implementation="sdpa",
        quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True,
                                               bnb_4bit_compute_dtype=dtype, llm_int8_skip_modules=["vision_tower", "multi_modal_projector", "lm_head"]))
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()
    model = get_peft_model(model, LoraConfig(r=16, lora_alpha=16, lora_dropout=0.05, target_modules=r".*language_model.*\.(q|k|v|o)_proj"))
    weights = [p for p in model.parameters() if p.requires_grad]
    for p in weights:
        p.data = p.data.float()
    model.print_trainable_parameters()

    images = find("images_normalized")
    items = json.loads(find("split.json").read_text())
    def load(item):
        uid, rest = item["image"].removeprefix("CXR").split("_", 1)
        image = Image.open(images / f"{uid}_{rest.removesuffix('.png')}.dcm.png").convert("RGB")
        return example(processor, item, image).to(0)

    optimizer = torch.optim.AdamW(weights, lr=2e-4)
    scaler = torch.amp.GradScaler("cuda", enabled=name == "float16")
    losses, start = [], time.time()
    model.train()
    for step in range(STEPS):
        total = 0.0
        for item in items["train"][step * ACCUMULATE:(step + 1) * ACCUMULATE]:
            batch = load(item)
            batch["pixel_values"] = batch["pixel_values"].to(dtype)
            with torch.autocast("cuda", dtype=dtype):
                loss = model(**batch).loss / ACCUMULATE
            scaler.scale(loss).backward()
            total += loss.item()
        scaler.unscale_(optimizer)
        torch.nn.utils.clip_grad_norm_(weights, 1.0)
        scaler.step(optimizer); scaler.update(); optimizer.zero_grad()
        losses.append(round(total, 4))
        if step % 5 == 0:
            print(name, step, losses[-1], flush=True)
    seconds = (time.time() - start) / (STEPS * ACCUMULATE)

    model.eval()
    item = items["dev"][0]
    batch = load(item)
    batch["pixel_values"] = batch["pixel_values"].to(dtype)
    n = int((batch.pop("labels") == -100).sum())
    batch = {k: v[:, :n] if k != "pixel_values" else v for k, v in batch.items()}
    with torch.no_grad(), torch.autocast("cuda", dtype=dtype):
        out = model.generate(**batch, max_new_tokens=150, do_sample=False)
    result = {"dtype": name, "losses": losses, "seconds_per_example": round(seconds, 2),
              "peak_gb": round(torch.cuda.max_memory_allocated() / 1e9, 2), "written": processor.decode(out[0, n:], skip_special_tokens=True),
              "radiologist": item["findings"] + " " + item["impression"]}
    pathlib.Path(f"/kaggle/working/trial_{name}.json").write_text(json.dumps(result, indent=1))

if __name__ == "__main__":
    train(sys.argv[1]) if len(sys.argv) > 1 else main()
