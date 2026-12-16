<div align="center">

# ANA-ECC

### Atomic Neural Architecture with Empty Cognitive Cores

**v0.4 — Bipolar Atomic Memory: learning without growing the active model**

[![DOI v0.4](https://zenodo.org/badge/DOI/10.5281/zenodo.24737292.svg)](https://doi.org/10.5281/zenodo.24737292)
[![DOI all versions](https://img.shields.io/badge/DOI%20%28all%20versions%29-10.5281%2Fzenodo.24635573-1f6feb)](https://doi.org/10.5281/zenodo.24635573)
![version](https://img.shields.io/badge/version-0.4-1f6feb)
![tests](https://img.shields.io/badge/invariant%20tests-17%2F17%20pass-2ea44f)
![license](https://img.shields.io/badge/license-CC%20BY%204.0-lightgrey)
![python](https://img.shields.io/badge/python-3.11%2B-3776ab)

**Abdulrahman AL-Doshi** · Independent Researcher, Saudi Arabia · ORCID [0009-0005-2211-9517](https://orcid.org/0009-0005-2211-9517)

[English](#english) · [العربية](#arabic) · [Paper EN](v0.4/paper/ANA-ECC_v0.4_EN.pdf) · [الورقة AR](v0.4/paper/ANA-ECC_v0.4_AR.pdf) · [Previous version v0.3](README_v0.3.md)

![ANA-ECC v0.4 overview](v0.4/paper/figures/g01_overview.svg)

</div>

---

<a id="english"></a>

## English

### In one paragraph

ANA-ECC separates **what a system knows** from **the part that reasons**. Knowledge lives as small, addressable, versioned and repairable **knowledge atoms**; the reasoner is an **empty cognitive core** that holds no stored facts and fetches only what each request needs. Version 0.4 asks the next question: *how can such a system keep learning while the part that computes stays the same size?* The answer is a **Dynamic Bipolar Atomic Memory (DBAM)** — a fixed budget of active slots, a compressed and fingerprinted **Knowledge DNA (K-DNA)**, and crash-safe **migration → eviction → reactivation** loops — tested end-to-end with a **frozen Llama-3.2 1B/3B (Δθ = 0)**.

### Papers

| | English | العربية |
|---|---|---|
| **v0.4** paper (PDF) | [ANA-ECC_v0.4_EN.pdf](v0.4/paper/ANA-ECC_v0.4_EN.pdf) · 16 pp. | [ANA-ECC_v0.4_AR.pdf](v0.4/paper/ANA-ECC_v0.4_AR.pdf) · 17 pp. |
| v0.4 source (HTML) | [EN](v0.4/paper/ANA-ECC_v0.4_EN.html) | [AR](v0.4/paper/ANA-ECC_v0.4_AR.html) |
| v0.3 paper (PDF) | [ANA-ECC_v0.3_EN.pdf](paper/ANA-ECC_v0.3_EN.pdf) | [ANA-ECC_v0.3_AR.pdf](paper/ANA-ECC_v0.3_AR.pdf) |
| v0.4 Zenodo record | [10.5281/zenodo.24737292](https://doi.org/10.5281/zenodo.24737292) | |
| v0.3 Zenodo record | [10.5281/zenodo.24635574](https://doi.org/10.5281/zenodo.24635574) | |
| All versions (concept DOI) | [10.5281/zenodo.24635573](https://doi.org/10.5281/zenodo.24635573) | |

### What v0.4 adds

| Component | Role |
|---|---|
| **Bipolar active pool** | At most `K_max` slots in three states: `A⁺` (learning), `A⁰` (empty), `A⁰*` (temporary recalled copy). The computing part never grows. |
| **K-DNA** | Deterministic, compressed encoding of an accepted knowledge item with a SHA-256 fingerprint; `Decode(Encode(K)) = K`. |
| **Dormant segment `A⁻`** | Append-only store of K-DNA records; knowledge is kept here, not in the active model. |
| **KDAC index + write-ahead journal** | Maps every address to offset, fingerprint, version and status; makes migration crash-safe. |
| **Hierarchical routing** | Block → cell → stem cell → atom; reactivates only the addressed atoms and follows typed links. |
| **Empty computational cell** | Routes, reactivates, answers with a trace `τ`, then releases the slots. |
| **Nine invariants (I1–I9)** | Stated in the paper, no-loss under crashes proven by case analysis, checked by 17 tests. |

#### Lifecycle of a knowledge item

![Lifecycle](v0.4/paper/figures/g02_lifecycle.svg)

#### Knowledge DNA and crash-safe migration

![K-DNA](v0.4/paper/figures/g03_kdna.svg)

![Migration](v0.4/paper/figures/g04_migration.svg)

#### Hierarchical routing and fault localization through traces

![Routing](v0.4/paper/figures/g05_routing.svg)

![Localization](v0.4/paper/figures/g06_localization.svg)

### Experiments and measured results

All numbers below are measured and come from `v0.4/results/*.json` (CPU experiments: 5 seeds; language-model experiments: 3 seeds).

| # | Question | Result |
|---|---|---|
| **E12** | Does the active model stay fixed while knowledge grows? | Peak active slots **64 = K_max** while dormant knowledge grew to **100,000 atoms** (20.4 MB); recall latency 14 µs → 17 µs |
| E12 | Does the cache behave as theory predicts? | `A⁰` hit rate under Zipf **25.0 %** vs Che approximation **24.9 %** (K = 64) |
| **E13** | Is K-DNA lossless and tamper-evident? | `Decode(Encode(K)) = K` for **100 %** of 100,000 atoms, 3.0× compression; **0** silent corruptions under 25,000 bit flips |
| **E14** | Does anti-duplication avoid false merges? | **0** false merges (AADC) vs **400** for a subject+relation baseline |
| **E15** | Is knowledge lost when migration crashes? | **0** items lost across **2,000** injected crashes |
| **E16** | Hierarchical vs flat routing | **100 %** top-1 with **20** comparisons vs **36** for flat |
| **E17** | Can a frozen 1B model use new knowledge? (2,280 invented facts) | closed-book **0.0 %** · flat RAG **31.9 %** · ANA **70.2 %** · ANA + verification cell **99.6 %** — a closed-book 3B scores 0.0 % |
| **E18** | Cost of an edit | **4.5 ms** per edit, no training; rollback restores previous answers |
| **E19** | Can wrong atoms be found from answer traces? | precision **100 %**, recall **100 %**, checking ~510 of 2,280 atoms |
| **E20** | Two-hop questions, frozen 1B | flat RAG **1.7 %** · ANA **87.0 %** · ANA + verification cell **99.7 %** |
| **E21** | Atom-trained 1B reader (LoRA, 0.91 % params), no verification cell | single-hop **100.0 %** · two-hop **99.3 %** · later-edited facts **100.0 %**; general closed-book knowledge **96.7 % → 90.0 %** (30 questions) |

#### Fixed active budget while knowledge grows (E12)

![Budget](v0.4/paper/figures/c01_budget.svg)

#### K-DNA integrity and compression (E13)

![K-DNA results](v0.4/paper/figures/c02_kdna.svg)

#### Anti-duplication and routing (E14, E16)

![Dedup and routing](v0.4/paper/figures/c03_dedup_routing.svg)

#### Knowledge acquisition by a frozen 1B/3B model (E17)

![LLM acquisition](v0.4/paper/figures/c04_llm_acquisition.svg)

#### Edits, localization and two-hop reasoning (E18–E20)

![Update, localization, hops](v0.4/paper/figures/c05_llm_update_loc_hops.svg)

#### Atom-trained reader with LoRA (E21)

![LoRA](v0.4/paper/figures/c06_lora.svg)

### Limitations, stated plainly

- Knowledge is **synthetic and relational**; synonym deduplication recall is **0 %**.
- Routing and entity matching are **lexical**.
- The verification cell's gain belongs to the **system**, not to the 1B reader alone; the trained reader also lifts flat RAG on single-hop lookup.
- Two negative results: a single-atom context lowers the frozen 1B to **28.4 %**, and the LoRA adapter costs some general knowledge.
- Agents, tools and the **10B target were not tested**.

### Reproduce

Requires Python 3.11+, NumPy, pytest; LLM experiments need [Ollama](https://ollama.com); E21 needs torch (CUDA) + transformers + peft.

```bash
cd v0.4/code
python -m pytest -q tests                      # 17 invariant tests
python experiments/cpu_experiments.py          # E12–E16
ollama pull llama3.2:1b && ollama pull llama3.2:3b
python experiments/llm_experiments.py          # E17–E20
python experiments/theory.py                   # Che / MDL / Landauer
python experiments/lora_data.py && python experiments/lora_train.py && python experiments/lora_eval.py   # E21
cd ../paper/build && python figures.py && python charts.py && python build_paper.py
```

### Repository layout

```
v0.4/code/dbam/          address · knowledge · kdna · dormant · journal · kdac · active · memory · routing · workspace · world
v0.4/code/tests/         17 invariant tests
v0.4/code/experiments/   E12–E21 scripts
v0.4/results/            raw JSON results (source of every number in the paper)
v0.4/paper/              EN + AR papers (PDF, HTML), figures/, build/
v0.4/Zenodo_Release/     code, results and LoRA adapter bundles
experiments/, paper/     v0.3 prototype, E1–E11 and papers (see README_v0.3.md)
```

### Version history

- **v0.4 (Dec 2026)** — Bipolar atomic memory, K-DNA, lifecycle loops, frozen 1B/3B and LoRA experiments (E12–E21).
- **v0.3 (Nov 2026)** — Knowledge parity checks and syndrome decoding, faithfulness–robustness identity, prototype and E1–E11. Full description: [README_v0.3.md](README_v0.3.md) · DOI [10.5281/zenodo.24635574](https://doi.org/10.5281/zenodo.24635574).

### Citation

```bibtex
@misc{aldoshi2026anaecc,
  author = {AL-Doshi, Abdulrahman},
  title  = {ANA-ECC v0.4: Bipolar Atomic Memory -- Learning Without Growing the Active Model},
  year   = {2026},
  doi    = {10.5281/zenodo.24737292},
  url    = {https://doi.org/10.5281/zenodo.24737292},
  note   = {Research preprint. Code: https://github.com/D0shi-Eng/ANA-ECC},
}
```

---

<a id="arabic"></a>

<div dir="rtl">

## العربية

### الفكرة باختصار

تفصل ANA-ECC بين **ما يعرفه النظام** و**الجزء الذي يفكّر**. تُخزَّن المعرفة في **ذرّات معرفية** صغيرة قابلة للعنونة والإصدار والتحقق والإصلاح، بينما المُستدِلّ **نواة إدراكية فارغة** لا تحمل حقائق مخزّنة وتجلب ما يحتاجه كل طلب فقط. يطرح الإصدار 0.4 السؤال التالي: *كيف يواصل النظام التعلّم بينما يبقى الجزء الحسابي بالحجم نفسه؟* والجواب **ذاكرة ذرية ثنائية القطب ديناميكية (DBAM)**: ميزانية ثابتة من الخانات النشطة، و**حمض نووي معرفي (K-DNA)** مضغوط ومبصوم، وحلقات **ترحيل ← إخلاء ← إعادة تنشيط** آمنة من الانهيار، مع اختبار كامل على **Llama-3.2 1B/3B مجمّد (Δθ = 0)**.

### ما الجديد في v0.4

- **مجمّع نشط ثنائي القطب:** حدّ أقصى `K_max` من الخانات بثلاث حالات `A⁺` (تعلّم) و`A⁰` (فارغة) و`A⁰*` (نسخة مُستدعاة مؤقتاً).
- **K-DNA:** ترميز حتمي مضغوط مع بصمة SHA-256، ويتحقق `Decode(Encode(K)) = K`.
- **قطاع خامد `A⁻`** للإلحاق فقط، و**فهرس KDAC** مع **سجل كتابة مسبقة** يجعل الترحيل آمناً من الانهيار.
- **توجيه هرمي:** كتلة ← خلية ← خلية جذعية ← ذرّة، مع تتبّع الروابط المصنّفة بين الذرّات.
- **تسعة ثوابت (I1–I9)** مع برهان عدم الفقد عند الانهيار، و17 اختباراً كلها ناجحة.

### النتائج المقاسة

| التجربة | النتيجة |
|---|---|
| E12 — ثبات النموذج النشط | ذروة الخانات النشطة **64 = K_max** بينما نمت المعرفة إلى **100,000 ذرّة** |
| E12 — مطابقة النظرية | معدل الإصابة **25.0%** مقابل تقريب Che **24.9%** |
| E13 — سلامة K-DNA | استرجاع تام **100%**، وضغط 3.0×، و**0** فساد صامت تحت 25,000 قلب بت |
| E14 — منع التكرار | **0** دمج خاطئ مقابل **400** للخط الأساسي |
| E15 — الانهيارات | **0** فقد عبر **2,000** انهيار مُحقَن |
| E16 — التوجيه الهرمي | **100%** بـ **20** مقارنة مقابل **36** للتوجيه المسطّح |
| E17 — نموذج 1B مجمّد على 2,280 حقيقة مخترعة | مغلق **0.0%** · RAG مسطّح **31.9%** · ANA **70.2%** · ANA + خلية التحقق **99.6%** |
| E18 — كلفة التعديل | **4.5 ms** لكل تعديل بلا تدريب، مع تراجع يعيد الإجابات السابقة |
| E19 — تحديد الذرّات الخاطئة عبر الأثر | دقة **100%** واستدعاء **100%** |
| E20 — أسئلة القفزتين | RAG مسطّح **1.7%** · ANA **87.0%** · مع خلية التحقق **99.7%** |
| E21 — قارئ 1B مدرَّب على الذرّات (LoRA بنسبة 0.91%) | قفزة واحدة **100.0%** · قفزتان **99.3%** · حقائق معدّلة **100.0%**؛ المعرفة العامة **96.7% ← 90.0%** |

الرسوم البيانية لكل تجربة معروضة في القسم الإنجليزي أعلاه.

### الحدود بصراحة

- المعرفة **اصطناعية وعلائقية**، واستدعاء دمج المترادفات **0%**.
- التوجيه ومطابقة الكيانات **معجمية**.
- مكسب خلية التحقق يُنسب إلى **النظام** لا إلى قارئ 1B وحده.
- نتيجتان سلبيتان: سياق الذرّة الواحدة يخفض النموذج المجمّد إلى **28.4%**، ومحوّل LoRA يكلّف بعض المعرفة العامة.
- لم تُختبر الوكلاء ولا الأدوات ولا **هدف 10B**.

### الإصدارات السابقة

وصف الإصدار 0.3 الكامل (فحوص التكافؤ المعرفي، فكّ المتلازمة، التجارب E1–E11): [README_v0.3.md](README_v0.3.md).

</div>

---

<div align="center">

License: **CC BY 4.0** ([LICENSE](LICENSE), [NOTICE](NOTICE)) · © 2026 Abdulrahman AL-Doshi

</div>
