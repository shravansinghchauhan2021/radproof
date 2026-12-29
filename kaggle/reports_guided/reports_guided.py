"""Third fine-tuning run, "guided". The earlier runs asked the writer to spot diseases and word the report in one go, and picking the most
likely wording collapsed onto one short "normal" text. Here a separate detector's findings are part of the prompt, and several drafts are
sampled per practice patient so that a later step can pick the most agreed-on one. In training the prompt carries the radiologist's own
findings; for practice patients it carries the detector's. The untrained model gets the same prompt and the same number of drafts.
Uses both T4s in float32 (the T4 has no real bfloat16 and float16 gives NaN). The locked test split is never read here.
Without a GPU it runs a tiny rehearsal of the same steps."""
import json, math, os, pathlib, random, subprocess, sys, time

EPOCHS, PER_GPU, LR, HOURS, SICK, DRAFTS = 2, 4, 2e-4, 8.0, 0.5, 12
PROMPT = ("You are a radiologist. Write a short report for this frontal chest X-ray in exactly this form:\n"
          "Findings: <findings>\nImpression: <impression>\n"
          "A separate disease detector reports for this X-ray: ")
WORK = pathlib.Path("/kaggle/working")
find = lambda name: next(pathlib.Path("/kaggle/input").rglob(name))

def main():
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "bitsandbytes", "peft"], check=True)
    import torch
    n = max(torch.cuda.device_count(), 1)
    jobs = [subprocess.Popen([sys.executable, __file__, str(r), str(n)], env={**os.environ, "MASTER_ADDR": "127.0.0.1", "MASTER_PORT": "29511"})
            for r in range(n)]
    while any(j.poll() is None for j in jobs):  # if one GPU fails, stop the other instead of wasting free hours
        if any(j.poll() not in (None, 0) for j in jobs):
            [j.kill() for j in jobs]
        time.sleep(5)
    assert all(j.returncode == 0 for j in jobs), [j.returncode for j in jobs]
    for name in sorted({p.stem.rsplit("_", 1)[0] for p in WORK.glob("*_[01].json")}):
        rows = [x for r in range(n) for x in json.loads((WORK / f"{name}_{r}.json").read_text())]
        (WORK / f"dev_{name}.json").write_text(json.dumps(sorted(rows, key=lambda x: x["id"]), indent=1))
        print(name, len(rows), json.dumps(rows[:2], indent=1))

def work(rank, world):
    import torch, torch.distributed as dist
    from peft import LoraConfig, get_peft_model
    from PIL import Image
    from transformers import AutoModelForImageTextToText, AutoProcessor, BitsAndBytesConfig
    from transformers.modeling_outputs import BaseModelOutputWithPooling

    gpu, start = torch.cuda.is_available(), time.time()
    device = f"cuda:{rank}" if gpu else "cpu"
    if gpu:
        torch.cuda.set_device(rank)
    dist.init_process_group("nccl" if gpu else "gloo", rank=rank, world_size=world)
    def say(*a):
        if rank == 0:
            print(round((time.time() - start) / 60, 1), "min", *a, flush=True)

    path = find("medgemma-1.5-4b-it")
    processor = AutoProcessor.from_pretrained(path)
    model = AutoModelForImageTextToText.from_pretrained(
        path, dtype=torch.float32, device_map={"": device}, attn_implementation="sdpa",
        quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=torch.float32, llm_int8_skip_modules=["vision_tower", "multi_modal_projector", "lm_head"]))
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()
    torch.manual_seed(7)  # both GPUs must start from the same adapter
    inner = model.model
    model = get_peft_model(model, LoraConfig(r=16, lora_alpha=16, lora_dropout=0.05, target_modules=r".*language_model.*\.(q|k|v|o)_proj"))
    weights = [p for p in model.parameters() if p.requires_grad]
    torch.manual_seed(100 + rank)
    say("model loaded")

    split = json.loads(find("split.json").read_text())
    train, dev = split["train"], split["dev"]
    weight = json.loads(find("finding_weights.json").read_text())
    hints = json.loads(find("hints.json").read_text())  # {id: "pleural effusion, cardiomegaly" or "no disease"}
    assert not any(x["id"] in hints for x in split["test"])
    assert sum(hints[x["id"]] != "no disease" for x in split["dev"]) > 50, "old hints file: practice patients have no detector findings"
    random.Random(7).shuffle(train); random.Random(7).shuffle(dev)
    if not gpu:
        train, dev = train[:PER_GPU], dev[:2]
    images = find("images_normalized")

    def encode(item):
        """Labels are -100 on the prompt, so the loss is counted on the report only."""
        uid, rest = item["image"].removeprefix("CXR").split("_", 1)
        image = Image.open(images / f"{uid}_{rest.removesuffix('.png')}.dcm.png").convert("RGB")
        user = {"role": "user", "content": [{"type": "image", "image": image}, {"type": "text", "text": PROMPT + hints[item["id"]] + "."}]}
        report = f"Findings: {item['train_findings']}\nImpression: {item['train_impression']}"
        options = dict(tokenize=True, return_dict=True, return_tensors="pt")
        prompt = processor.apply_chat_template([user], add_generation_prompt=True, **options)
        full = processor.apply_chat_template([user, {"role": "assistant", "content": [{"type": "text", "text": report}]}], **options)
        n = prompt["input_ids"].shape[1]
        assert (full["input_ids"][:, :n] == prompt["input_ids"]).all(), "prompt is not a prefix of the full example"
        full["labels"] = full["input_ids"].clone()
        full["labels"][:, :n] = -100
        return dict(full), n

    # Image features are computed once per X-ray, then the model is handed the saved ones.
    def use(batch, features):
        out = {k: v.to(device) for k, v in batch.items() if k != "pixel_values"}
        return {**out, "mm_encoder_outputs": {"image": BaseModelOutputWithPooling(pooler_output=features.to(device))}}

    def prepare(items):
        ready = []
        for i, item in enumerate(items):
            batch, n = encode(item)
            with torch.no_grad():
                tensor = inner.get_image_features(batch["pixel_values"].to(device), return_dict=True).pooler_output
            assert torch.isfinite(tensor).all(), "invalid image features"
            if i == 0:
                model.eval()
                with torch.no_grad():
                    a = model(**{k: v.to(device) for k, v in batch.items()}).loss.item()
                    b = model(**use(batch, tensor)).loss.item()
                say("loss with fresh / saved image features", a, b)
                assert abs(a - b) < 1e-3
            del batch["pixel_values"]
            ready.append((item, batch, n, tensor.cpu()))
            if i % 200 == 0:
                say("image features", i, "of", len(items))
        return ready

    dev_ready = prepare(dev[rank::world])
    train_ready = prepare(train[rank::world][:len(train) // world])  # same count on each GPU

    def write(name, size=2):
        model.eval()
        rows, todo = [], sorted(dev_ready, key=lambda x: x[2])
        for i in range(0, len(todo), size):
            part = todo[i:i + size]
            longest = max(n for _, _, n, _ in part)
            pad = lambda key, fill: torch.cat([torch.nn.functional.pad(b[key][:, :n], (longest - n, 0), value=fill) for _, b, n, _ in part])
            batch = {"input_ids": pad("input_ids", processor.tokenizer.pad_token_id), "attention_mask": pad("attention_mask", 0),
                     "token_type_ids": pad("token_type_ids", 0)}
            with torch.no_grad():
                out = model.generate(**use(batch, torch.cat([f for *_, f in part])), max_new_tokens=160 if gpu else 12, do_sample=True, temperature=1.0, top_p=0.95,
                                     num_return_sequences=DRAFTS if gpu else 2)
            texts = processor.batch_decode(out[:, longest:], skip_special_tokens=True)
            each = len(texts) // len(part)
            rows += [{"id": item["id"], "drafts": [t.strip() for t in texts[j * each:(j + 1) * each]], "radiologist": f"{item['findings']} {item['impression']}"}
                     for j, (item, *_) in enumerate(part)]
            if i % 40 == 0:
                say(name, "patients", i, "of", len(todo))
        (WORK / f"{name}_{rank}.json").write_text(json.dumps(rows))
        say(name, "reports written")

    def average(x):
        t = torch.tensor([x], device=device)
        dist.all_reduce(t)
        return t.item() / world

    def dev_loss():
        model.eval()
        with torch.no_grad():
            return average(sum(model(**use(b, f)).loss.item() for _, b, _, f in dev_ready) / len(dev_ready))

    history = [{"epoch": 0, "dev_loss": dev_loss()}]
    say(history[-1])
    with model.disable_adapter():
        write("untuned")
    steps = len(train_ready) // PER_GPU
    total = EPOCHS * steps
    optimizer = torch.optim.AdamW(weights, lr=LR)
    schedule = torch.optim.lr_scheduler.LambdaLR(optimizer, lambda s: min((s + 1) / 20, 0.5 + 0.5 * math.cos(math.pi * s / total)))
    for epoch in range(1, EPOCHS + 1):
        began, running = time.time(), 0.0
        rng, size = random.Random(1000 * epoch + rank), len(train_ready)
        sick = [x for x in train_ready if x[0]["id"] in weight]
        rest = [x for x in train_ready if x[0]["id"] not in weight]
        n_sick = round(SICK * size) if sick and rest else 0
        order = rng.choices(sick, [weight[x[0]["id"]] for x in sick], k=n_sick) if n_sick else []
        order += rng.sample(rest, size - n_sick) if n_sick else train_ready
        rng.shuffle(order)
        say("examples with a finding", sum(x[0]["id"] in weight for x in order), "of", len(order))
        model.train()
        for step in range(steps):
            for _, b, _, f in order[step * PER_GPU:(step + 1) * PER_GPU]:
                loss = model(**use(b, f)).loss / PER_GPU
                loss.backward()
                running += loss.item()
            for p in weights:
                dist.all_reduce(p.grad)
                p.grad /= world
            torch.nn.utils.clip_grad_norm_(weights, 1.0)
            optimizer.step(); schedule.step(); optimizer.zero_grad()
            assert math.isfinite(running), "loss is not a number"
            if step % 20 == 0:
                say("epoch", epoch, "step", step, "of", steps, "loss", round(running / (step + 1), 4))
        history.append({"epoch": epoch, "train_loss": average(running / steps), "dev_loss": dev_loss(), "minutes": round((time.time() - began) / 60, 1)})
        say(history[-1])
        if rank == 0:
            model.save_pretrained(WORK / f"adapter_epoch{epoch}")
        write(f"epoch{epoch}")
        if rank == 0:
            (WORK / "history.json").write_text(json.dumps(history, indent=1))
        if average(float(time.time() - start + (time.time() - began) > HOURS * 3600)) > 0:
            say("stopping early to stay inside the time limit")
            break
    if gpu:
        say("peak GPU memory GB", round(torch.cuda.max_memory_allocated() / 1e9, 1))
    dist.destroy_process_group()

if __name__ == "__main__":
    work(int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else main()
