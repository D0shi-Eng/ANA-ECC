"""E21 — تقييم القارئ الأساسي مقابل القارئ الذري (LoRA) بالمسار نفسه (HF، bf16، توليد جشع).

نفس عوالم التقييم ونفس الأسئلة المحجوبة في E17/E18/E20 (البذور 1–3)، دون خلية التحقق.
ويقيس أيضًا الاحتفاظ بالمعرفة العامة (أسئلة حقيقية دون ذرات) للكشف عن أي ضرر جانبي.
الناتج: v0.4/results/v04_lora.json
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

sys.path.insert(0, str(Path(__file__).parent))
import llm_experiments as L  # noqa: E402
from dbam import world  # noqa: E402
from dbam.knowledge import Knowledge  # noqa: E402
from lora_train import BASE, OUT as ADAPTER, gpu_temp  # noqa: E402

RES = Path(__file__).resolve().parents[2] / "results" / "v04_lora.json"
GENERAL = [("What is the capital of France?", "paris"), ("What is the capital of Japan?", "tokyo"),
           ("What is the chemical symbol for gold?", "au"), ("How many days are in a week?", "7"),
           ("What planet is known as the Red Planet?", "mars"), ("What is 12 times 12?", "144"),
           ("Who wrote Romeo and Juliet?", "shakespeare"), ("What is the largest ocean?", "pacific"),
           ("What gas do plants absorb from the air?", "carbon dioxide"), ("What is the boiling point of water in Celsius?", "100"),
           ("What is the capital of Italy?", "rome"), ("How many continents are there?", "7"),
           ("What is the square root of 81?", "9"), ("What is the capital of Egypt?", "cairo"),
           ("Which animal is known as the king of the jungle?", "lion"), ("What color is the sky on a clear day?", "blue"),
           ("What is the freezing point of water in Celsius?", "0"), ("What is the capital of Saudi Arabia?", "riyadh"),
           ("How many legs does a spider have?", "8"), ("What is the largest planet in the solar system?", "jupiter"),
           ("What language is spoken in Brazil?", "portuguese"), ("What is H2O commonly called?", "water"),
           ("What is the capital of Germany?", "berlin"), ("How many sides does a hexagon have?", "6"),
           ("Who painted the Mona Lisa?", "vinci"), ("What is the currency of Japan?", "yen"),
           ("What is 15 plus 27?", "42"), ("What is the capital of Canada?", "ottawa"),
           ("Which organ pumps blood through the body?", "heart"), ("What is the tallest mountain on Earth?", "everest")]


class Reader:
    def __init__(self):
        self.tok = AutoTokenizer.from_pretrained(BASE)
        self.tok.pad_token = self.tok.eos_token
        self.tok.padding_side = "left"
        base = AutoModelForCausalLM.from_pretrained(BASE, dtype=torch.bfloat16).cuda()
        self.model = PeftModel.from_pretrained(base, ADAPTER).eval()

    @torch.no_grad()
    def answer(self, prompts, lora: bool, bs=32):
        out = []
        for i in range(0, len(prompts), bs):
            chunk = [self.tok.apply_chat_template([{"role": "user", "content": p}], tokenize=False,
                                                  add_generation_prompt=True) for p in prompts[i:i + bs]]
            enc = self.tok(chunk, return_tensors="pt", padding=True, add_special_tokens=False).to("cuda")
            gen = lambda: self.model.generate(**enc, max_new_tokens=16, do_sample=False,  # noqa: E731
                                              pad_token_id=self.tok.eos_token_id)
            if lora:
                g = gen()
            else:
                with self.model.disable_adapter():
                    g = gen()
            out += self.tok.batch_decode(g[:, enc["input_ids"].shape[1]:], skip_special_tokens=True)
        if gpu_temp() >= 80:
            sys.exit("توقف: حرارة GPU ≥ 80°م")
        return out


def score(R, items, getter, lora):
    prompts = [L.prompt(q, getter(q)) for q, _, _ in items]
    resp = R.answer(prompts, lora)
    return float(np.mean([L.correct(r, v) for r, (_, _, v) in zip(resp, items)]))


def main():
    R = Reader()
    res = {}
    for seed in L.SEEDS:
        facts, links, m, ws, rag, qs, rng, d, _ = L.setup(seed)
        ent = lambda q: ws.gather(q, atom_level=False)[0]   # noqa: E731
        atom = lambda q: ws.gather(q)[0]                    # noqa: E731
        by = {}
        for k in facts:
            by.setdefault(k.subject, []).append(k)
        hops = []
        for ln in rng.sample(links, 100):
            kb = rng.choice(by[ln.value])
            hops.append((f"What is the {kb.relation} of the partner of the {ln.subject}?", kb, kb.value))
        r = {}
        t = time.perf_counter()
        for tag, lora in (("base", False), ("lora", True)):
            r[f"{tag}_closed"] = score(R, qs, lambda q: [], lora)
            r[f"{tag}_flatRAG1"] = score(R, qs, lambda q: rag.gather(q, 1), lora)
            r[f"{tag}_flatRAG"] = score(R, qs, rag.gather, lora)
            r[f"{tag}_ANAatom"] = score(R, qs, atom, lora); ws.finish()
            r[f"{tag}_ANA"] = score(R, qs, ent, lora); ws.finish()
            r[f"{tag}_hop_flatRAG"] = score(R, hops, rag.gather, lora)
            r[f"{tag}_hop_ANA"] = score(R, hops, ent, lora); ws.finish()
        # تحديث 100 حقيقة دون تدريب ثم السؤال عنها بالقارئين
        upd = []
        for q, k, _ in qs[:100]:
            nk = Knowledge(**{**k.__dict__}); nk.value = world._value(rng) + "u"
            m.correct(nk); upd.append((q, k, nk.value))
        for tag, lora in (("base", False), ("lora", True)):
            r[f"{tag}_updated"] = score(R, upd, ent, lora); ws.finish()
        r["seconds"] = time.perf_counter() - t
        res[str(seed)] = r
        print("seed", seed, {k: round(v, 3) for k, v in r.items()}, flush=True)
    resp_b = R.answer([q + " Answer briefly." for q, _ in GENERAL], False)
    resp_l = R.answer([q + " Answer briefly." for q, _ in GENERAL], True)
    res["general"] = {"n": len(GENERAL),
                      "base": float(np.mean([a in r.lower() for r, (_, a) in zip(resp_b, GENERAL)])),
                      "lora": float(np.mean([a in r.lower() for r, (_, a) in zip(resp_l, GENERAL)]))}
    print("general", res["general"])
    RES.write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
