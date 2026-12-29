"""Practice patients only: does the trained writer word its reports better with less random decoding? For each epoch's adapter it writes
one greedy report and 6 drafts at temperature 0.6, and the untrained model one greedy report, all with the detector's findings in the prompt.
Without a GPU it rehearses on two practice patients."""
import json, os, pathlib, subprocess, sys, time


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
    for name in ("untuned_greedy", "e1_greedy", "e1_t06", "e2_greedy", "e2_t06"):
        rows = [x for r in range(n) for x in json.loads((WORK / f"{name}_{r}.json").read_text())]
        (WORK / f"test_{name}.json").write_text(json.dumps(sorted(rows, key=lambda x: x["id"]), indent=1))
        print(name, len(rows), "reports")

def work(rank, world):
    import torch, torch.distributed as dist
    from peft import PeftModel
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
    inner = model.model
    model = PeftModel.from_pretrained(model, find("adapter_epoch1"), adapter_name="e1").eval()
    model.load_adapter(find("adapter_epoch2"), adapter_name="e2")
    say("model loaded")

    split = json.loads(find("split.json").read_text())
    people = split["dev"] if gpu else split["dev"][:2]
    hints = json.loads(find("hints.json").read_text())
    assert all(x["id"] in hints for x in people)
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

    ready = prepare(people[rank::world])

    def write(name, temperature=None, drafts=1, size=4):
        model.eval()
        rows, todo = [], sorted(ready, key=lambda x: x[2])
        for i in range(0, len(todo), size):
            part = todo[i:i + size]
            longest = max(n for _, _, n, _ in part)
            pad = lambda key, fill: torch.cat([torch.nn.functional.pad(b[key][:, :n], (longest - n, 0), value=fill) for _, b, n, _ in part])
            batch = {"input_ids": pad("input_ids", processor.tokenizer.pad_token_id), "attention_mask": pad("attention_mask", 0),
                     "token_type_ids": pad("token_type_ids", 0)}
            with torch.no_grad():
                out = model.generate(**use(batch, torch.cat([f for *_, f in part])), max_new_tokens=160 if gpu else 12, do_sample=bool(temperature), temperature=temperature, top_p=0.95 if temperature else None,
                                     num_return_sequences=drafts)
            texts = processor.batch_decode(out[:, longest:], skip_special_tokens=True)
            each = len(texts) // len(part)
            rows += [{"id": item["id"], "drafts": [t.strip() for t in texts[j * each:(j + 1) * each]], "radiologist": f"{item['findings']} {item['impression']}"}
                     for j, (item, *_) in enumerate(part)]
            if i % 40 == 0:
                say(name, "patients", i, "of", len(todo))
        (WORK / f"{name}_{rank}.json").write_text(json.dumps(rows))
        say(name, "reports written")

    for a in ("e1", "e2"):
        model.set_adapter(a)
        write(f"{a}_greedy")
        write(f"{a}_t06", 0.6, 6 if gpu else 2, size=2)
    with model.disable_adapter():
        write("untuned_greedy")
    if gpu:
        say("peak GPU memory GB", round(torch.cuda.max_memory_allocated() / 1e9, 1))
    dist.destroy_process_group()

if __name__ == "__main__":
    work(int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else main()
