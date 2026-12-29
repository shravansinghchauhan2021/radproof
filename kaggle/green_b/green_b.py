"""GREEN score (Ostmeier et al., 2024) with the official model StanfordAIMI/GREEN-RadLlama2-7b, in float16 like the official code, split over
both T4s. The prompt, chat template, greedy decoding to 2048 tokens and the parsing are copied from github.com/Stanford-AIMI/GREEN (MIT licence);
only the batching differs. Input green_systems.json = {"part": ..., "limit": n or null, "systems": [names in systems.json]}."""
import json, pathlib, re, subprocess, sys, time
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "transformers>=4.45,<4.50", "sentencepiece", "accelerate"], check=True)
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

def make_prompt(text1, text2, max_len=300):
    """
    Creates a prompt for evaluating the accuracy of a candidate radiology report in comparison to a reference radiology report.

    Args:
        text1 (str): Reference radiology report.
        text2 (str): Candidate radiology report.

    Returns:
        str: Formatted prompt string.
    """
    text1 = " ".join(text1.split()[:max_len])
    text2 = " ".join(text2.split()[:max_len])
    prompt = f"Objective: Evaluate the accuracy of a candidate radiology report in comparison to a reference radiology report composed by expert radiologists.\n\n    Process Overview: You will be presented with:\n\n    1. The criteria for making a judgment.\n    2. The reference radiology report.\n    3. The candidate radiology report.\n    4. The desired format for your assessment.\n\n    1. Criteria for Judgment:\n\n    For each candidate report, determine:\n\n    The count of clinically significant errors.\n    The count of clinically insignificant errors.\n\n    Errors can fall into one of these categories:\n\n    a) False report of a finding in the candidate.\n    b) Missing a finding present in the reference.\n    c) Misidentification of a finding's anatomic location/position.\n    d) Misassessment of the severity of a finding.\n    e) Mentioning a comparison that isn't in the reference.\n    f) Omitting a comparison detailing a change from a prior study.\n    Note: Concentrate on the clinical findings rather than the report's writing style. Evaluate only the findings that appear in both reports.\n\n    2. Reference Report:\n    {text1}\n\n    3. Candidate Report:\n    {text2}\n\n    4. Reporting Your Assessment:\n\n    Follow this specific format for your output, even if no errors are found:\n    ```\n    [Explanation]:\n    <Explanation>\n\n    [Clinically Significant Errors]:\n    (a) <Error Type>: <The number of errors>. <Error 1>; <Error 2>; ...; <Error n>\n    ....\n    (f) <Error Type>: <The number of errors>. <Error 1>; <Error 2>; ...; <Error n>\n\n    [Clinically Insignificant Errors]:\n    (a) <Error Type>: <The number of errors>. <Error 1>; <Error 2>; ...; <Error n>\n    ....\n    (f) <Error Type>: <The number of errors>. <Error 1>; <Error 2>; ...; <Error n>\n\n    [Matched Findings]:\n    <The number of matched findings>. <Finding 1>; <Finding 2>; ...; <Finding n>\n    ```\n"
    return prompt

def clean_responses(response):
    if "[Explanation]:" in response:
        if "<|assistant|>" in response:
            response = response.split("<|assistant|>")[-1]
        if (
            "[Explanation]:\n    <Explanation>\n" or "[Explanation]:\n<Explanation>"
        ) in response:
            response = response.split("[Explanation]:")[1]
        else:
            response = response.split("[Explanation]:")[-1]
    if "<|assistant|>" in response:
        response = response.split("<|assistant|>")[-1]
    return response.replace("</s>", "").replace("<unk>", "")


class Parser:
    categories = ["Clinically Significant Errors", "Clinically Insignificant Errors", "Matched Findings"]
    sub_categories = ["(a) False report of a finding in the candidate", "(b) Missing a finding present in the reference",
                      "(c) Misidentification of a finding's anatomic location/position", "(d) Misassessment of the severity of a finding",
                      "(e) Mentioning a comparison that isn't in the reference", "(f) Omitting a comparison detailing a change from a prior study"]
    def compute_green(self, response):
        sig_present, sig_errors = self.parse_error_counts(response, self.categories[0])
        matched_findings, _ = self.parse_error_counts(response, self.categories[2])

        if matched_findings == 0:
            return 0

        if sig_present is None or matched_findings is None:
            return None

        return matched_findings / (matched_findings + sum(sig_errors))

    def parse_error_counts(self, text, category, for_reward=False):
        if category not in self.categories:
            raise ValueError(
                f"Category {category} is not a valid category. Please choose from {self.categories}."
            )

        pattern = rf"\[{category}\]:\s*(.*?)(?:\n\s*\n|\Z)"
        category_text = re.search(pattern, text, re.DOTALL)

        sum_counts = 0
        sub_counts = [0 for i in range(6)]

        if not category_text:
            if for_reward:
                return None, None
            return sum_counts, sub_counts
        if category_text.group(1).startswith("No"):
            return sum_counts, sub_counts

        if category == "Matched Findings":
            counts = re.findall(r"^\b\d+\b(?=\.)", category_text.group(1))
            if len(counts) > 0:
                sum_counts = int(counts[0])
            return sum_counts, sub_counts
        else:
            sub_categories = [s.split(" ", 1)[0] + " " for s in self.sub_categories]
            matches = sorted(re.findall(r"\([a-f]\) .*", category_text.group(1)))

            if len(matches) == 0:
                matches = sorted(re.findall(r"\([1-6]\) .*", category_text.group(1)))
                sub_categories = [
                    f"({i})" + " " for i in range(1, len(self.sub_categories) + 1)
                ]

            for position, sub_category in enumerate(sub_categories):
                for match in range(len(matches)):
                    if matches[match].startswith(sub_category):
                        count = re.findall(r"(?<=: )\b\d+\b(?=\.)", matches[match])
                        if len(count) > 0:
                            sub_counts[position] = int(count[0])
            return sum(sub_counts), sub_counts

find = lambda name: json.loads(next(pathlib.Path("/kaggle/input").rglob(name)).read_text())
clean = lambda t: re.sub(r"[^\w.]*\b(findings|impression)\W*:\W*", " ", t, flags=re.I).strip() or "none"
job, systems = find("green_systems_b.json"), find("systems.json")
assert job["part"] == systems["part"]
people = {x["id"]: x for x in find("split.json")[job["part"]]}
ids = sorted(people)[job.get("start", 0):job["limit"] or None]  # "start" lets a check use patients not looked at before
name = "StanfordAIMI/GREEN-RadLlama2-7b"
tok = AutoTokenizer.from_pretrained(name, add_eos_token=True, use_fast=True, trust_remote_code=True, padding_side="left")
tok.chat_template = "{% for message in messages %}\n{% if message['from'] == 'human' %}\n{{ '<|user|>\n' + message['value'] + eos_token }}\n{% elif message['from'] == 'system' %}\n{{ '<|system|>\n' + message['value'] + eos_token }}\n{% elif message['from'] == 'gpt' %}\n{{ '<|assistant|>\n'  + message['value'] + eos_token }}\n{% endif %}\n{% if loop.last and add_generation_prompt %}\n{{ '<|assistant|>' }}\n{% endif %}\n{% endfor %}"
tok.pad_token = tok.eos_token
model = AutoModelForCausalLM.from_pretrained(name, torch_dtype=torch.float16, device_map="auto", trust_remote_code=True).eval()
parser, out, start = Parser(), {}, time.time()
for system in job["systems"]:
    prompts = [make_prompt(f"{people[i]['findings']} {people[i]['impression']}", clean(systems["systems"][system][i])) for i in ids]
    order = sorted(range(len(ids)), key=lambda k: len(prompts[k]))
    answers = [None] * len(ids)
    for b in range(0, len(order), 8):
        part = order[b:b + 8]
        chats = [tok.apply_chat_template([{"from": "human", "value": prompts[k]}, {"from": "gpt", "value": ""}], tokenize=False, add_generation_prompt=True) for k in part]
        enc = tok(chats, return_tensors="pt", padding=True, truncation=True, max_length=2048).to(model.device)
        with torch.inference_mode():
            gen = model.generate(**enc, eos_token_id=tok.eos_token_id, pad_token_id=tok.pad_token_id, max_length=2048, do_sample=False, temperature=None, top_p=None)
        for k, text in zip(part, tok.batch_decode(gen, skip_special_tokens=True)):
            answers[k] = clean_responses(text)
        if b % 80 == 0:
            print(system, b, "of", len(ids), round(time.time() - start), "s", flush=True)
    scores = [parser.compute_green(a) for a in answers]
    valid = [s for s in scores if s is not None]
    out[system] = {"green": round(sum(valid) / len(valid), 4), "valid": len(valid), "each": dict(zip(ids, scores)), "analysis": dict(zip(ids, answers))}
    print(system, "GREEN", out[system]["green"], "valid", len(valid), "of", len(ids), flush=True)
    if system == job["systems"][0]:
        print(answers[0][:1500], flush=True)
    pathlib.Path("/kaggle/working/green.json").write_text(json.dumps(out))  # keep finished systems if the run stops early
pathlib.Path("/kaggle/working/green.json").write_text(json.dumps(out))
