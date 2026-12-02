# ANA-ECC v0.4 — Bipolar Atomic Memory

**Learning without growing the active model.** Knowledge DNA (K-DNA), migration–eviction–reactivation loops, hierarchical routing, and a test with frozen Llama-3.2 1B/3B (Δθ = 0).

| | English | العربية |
|---|---|---|
| Paper (PDF) | [ANA-ECC_v0.4_EN.pdf](paper/ANA-ECC_v0.4_EN.pdf) | [ANA-ECC_v0.4_AR.pdf](paper/ANA-ECC_v0.4_AR.pdf) |
| Source (HTML) | [ANA-ECC_v0.4_EN.html](paper/ANA-ECC_v0.4_EN.html) | [ANA-ECC_v0.4_AR.html](paper/ANA-ECC_v0.4_AR.html) |

## Headline results (measured)

| Measure | Result |
|---|---|
| Active slots while knowledge grew to 100,000 atoms (E12) | peak 64 = K_max |
| A⁰ hit rate under Zipf vs. Che theory (E12) | 25.0% vs 24.9% at K=64 |
| Decode(Encode(K)) = K; silent corruption under 25,000 bit flips (E13) | 100%; 0 |
| Knowledge lost across 2,000 injected crashes (E15) | 0 |
| False merges, AADC vs subject+relation baseline (E14) | 0 vs 400 |
| Frozen 1B on 2,280 invented facts: closed / flat RAG / ANA / ANA + verification cell (E17) | 0.0% / 31.9% / 70.2% / 99.6% |
| Frozen 3B closed-book on the same facts | 0.0% |
| Two-hop questions, 1B: flat RAG / ANA / ANA + verification cell (E20) | 1.7% / 87.0% / 99.7% |
| Fault localization through traces, precision / recall (E19) | 100% / 100% |
| Atom-trained 1B reader (LoRA, 0.91% params), no verification cell: single-hop / two-hop / edited facts (E21) | 100.0% / 99.3% / 100.0% |
| Same LoRA: general closed-book knowledge, base → LoRA (30 questions) | 96.7% → 90.0% |

Limits are stated in §9 of the paper. The 10B target was **not tested**. Synonym deduplication recall is 0%, and the verification cell's gain belongs to the system, not to the 1B reader alone.

## Layout

```
code/dbam/          the package: address, knowledge, kdna, dormant, journal, kdac, active, memory, routing, workspace, world
code/tests/         17 invariant tests (pytest)
code/experiments/   cpu_experiments.py (E12–E16), llm_experiments.py (E17–E20, Ollama), theory.py
results/            v04_cpu.json, v04_llm.json, v04_theory.json (all paper numbers come from here)
paper/build/        figures.py, charts.py, paper_numbers.py, build_paper.py, templates
paper/figures/      6 engineering drawings (g01–g06) and 5 result charts (c01–c05)
```

## Reproduce

```powershell
cd v0.4/code; python -m pytest -q tests
python experiments/cpu_experiments.py
ollama pull llama3.2:1b; ollama pull llama3.2:3b; python experiments/llm_experiments.py
python experiments/theory.py
# E21 (needs a venv with torch cu128 + transformers + peft; adapter saved to v0.4/models/, not in git)
python experiments/lora_data.py; python experiments/lora_train.py; python experiments/lora_eval.py
cd ../paper/build; python figures.py; python charts.py; python build_paper.py
```

License: CC BY 4.0 (same as the repository).
