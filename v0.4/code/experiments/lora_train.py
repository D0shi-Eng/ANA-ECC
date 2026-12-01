"""E21 — تدريب «القارئ الذري»: LoRA على Llama-3.2-1B-Instruct ليقدّم الذرات على معرفته المسبقة.

الخسارة على رموز الإجابة فقط. يُحفظ المحوّل وحده (θ الأساسية لا تتغير؛ ΔLoRA صغيرة ومنفصلة).
يتوقف التدريب تلقائيًا إن تجاوزت حرارة GPU 80°م.
"""
import json
import math
import random
import subprocess
import sys
import time
from pathlib import Path

import torch
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[2]
BASE = "unsloth/Llama-3.2-1B-Instruct"   # نسخة غير مقيدة من أوزان Llama-3.2-1B-Instruct نفسها
OUT = ROOT / "models" / "atom-reader-lora"
LOG = ROOT / "results" / "lora_train_log.json"


def gpu_temp():
    r = subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader,nounits"],
                       capture_output=True, text=True)
    return float(r.stdout.strip().splitlines()[0])


def encode(tok, ex, max_len=384):
    msgs = [{"role": "user", "content": ex["prompt"]}]
    p = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    pi = tok(p, add_special_tokens=False)["input_ids"]
    ai = tok(ex["answer"] + tok.eos_token, add_special_tokens=False)["input_ids"]
    ids = (pi + ai)[-max_len:]
    labels = ([-100] * len(pi) + ai)[-max_len:]
    return ids, labels


def main(epochs=1, bs=16, lr=2e-4, r=16, seed=0):
    torch.manual_seed(seed); random.seed(seed)
    tok = AutoTokenizer.from_pretrained(BASE)
    tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(BASE, dtype=torch.bfloat16).cuda()
    n_base = sum(p.numel() for p in model.parameters())
    model = get_peft_model(model, LoraConfig(r=r, lora_alpha=2 * r, lora_dropout=0.05, task_type="CAUSAL_LM",
                                             target_modules=["q_proj", "k_proj", "v_proj", "o_proj",
                                                             "gate_proj", "up_proj", "down_proj"]))
    n_lora = sum(p.numel() for p in model.parameters() if p.requires_grad)
    data = [json.loads(l) for l in (ROOT / "results" / "lora_train.jsonl").read_text(encoding="utf-8").splitlines()]
    enc = [encode(tok, ex) for ex in data]
    steps = math.ceil(len(enc) / bs) * epochs
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=lr, weight_decay=0.0)
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1.0, (s + 1) / 20) * max(0.0, 1 - s / steps))
    model.train()
    log, step, t0, max_t = [], 0, time.perf_counter(), 0.0
    for ep in range(epochs):
        random.shuffle(enc)
        for i in range(0, len(enc), bs):
            batch = enc[i:i + bs]
            L = max(len(x) for x, _ in batch)
            ids = torch.tensor([x + [tok.pad_token_id] * (L - len(x)) for x, _ in batch]).cuda()
            lab = torch.tensor([y + [-100] * (L - len(y)) for _, y in batch]).cuda()
            att = torch.tensor([[1] * len(x) + [0] * (L - len(x)) for x, _ in batch]).cuda()
            loss = model(input_ids=ids, attention_mask=att, labels=lab).loss
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step(); sched.step(); opt.zero_grad()
            step += 1
            if step % 25 == 0 or step == steps:
                t = gpu_temp(); max_t = max(max_t, t)
                log.append({"step": step, "loss": float(loss), "temp_c": t})
                print(f"step {step}/{steps} loss {float(loss):.4f} temp {t:.0f}C", flush=True)
                if t >= 80:
                    sys.exit("توقف: حرارة GPU ≥ 80°م")
    OUT.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(OUT)
    LOG.write_text(json.dumps({"base": BASE, "base_params": n_base, "lora_params": n_lora,
                               "lora_fraction": n_lora / n_base, "examples": len(enc), "epochs": epochs,
                               "batch": bs, "lr": lr, "rank": r, "steps": steps,
                               "seconds": time.perf_counter() - t0, "max_temp_c": max_t, "log": log}, indent=1))
    print("saved", OUT, "lora params", n_lora, f"({n_lora / n_base:.2%})")


if __name__ == "__main__":
    main()
