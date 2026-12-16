# ANA-ECC — Atomic Neural Architecture with Empty Cognitive Cores

**Knowledge-Empty Reasoners over Addressable, Repairable Knowledge Atoms**
Architecture, a formal account of fault localization, and a first experimental test — **version 0.3 (November 2026)**

[![DOI v0.3](https://zenodo.org/badge/DOI/10.5281/zenodo.24635574.svg)](https://doi.org/10.5281/zenodo.24635574)

**Abdulrahman AL-Doshi** · Independent Researcher, Saudi Arabia · ORCID [0009-0005-2211-9517](https://orcid.org/0009-0005-2211-9517)

| | English | العربية |
|---|---|---|
| Paper (PDF) | [ANA-ECC_v0.3_EN.pdf](paper/ANA-ECC_v0.3_EN.pdf) | [ANA-ECC_v0.3_AR.pdf](paper/ANA-ECC_v0.3_AR.pdf) |
| Zenodo record | [10.5281/zenodo.24635574](https://doi.org/10.5281/zenodo.24635574) | [10.5281/zenodo.24635574](https://doi.org/10.5281/zenodo.24635574) |
| Source (HTML) | [ANA-ECC_v0.3_EN.html](paper/ANA-ECC_v0.3_EN.html) | [ANA-ECC_v0.3_AR.html](paper/ANA-ECC_v0.3_AR.html) |

The two papers have the same content in two languages: the English version runs to 21 pages and the Arabic version to 23. Both include 11 engineering diagrams and 6 result charts.

---

## English

### What is ANA-ECC?

Dense neural networks keep most of what they know inside shared weights. A single wrong fact is hard to find, and fixing it tends to disturb other facts. ANA-ECC takes the opposite starting point:

- **Knowledge atoms.** Explicit knowledge is stored as small records that can be addressed, versioned, verified and repaired: `a = (ID, K, V, E, D, Q, P, H)`.
- **Organization.** Atoms are grouped into **knowledge cores** (sub-fields), and cores into **knowledge blocks** (disciplines).
- **Empty cognitive core.** A trainable reasoner starts every task with an empty workspace (`S₀ = {X}`) and retrieves the atoms it needs through **filaments**. Filaments carry logged packets, so every answer has a trace `τ` of the atom versions that produced it.
- **Supervisory rings.** Answers are checked by a verification gate and by these rings before they are accepted.
- **Repair.** Faults are fixed by **transactional atom repair**, which ends in commit or roll-back and never changes the reasoner parameters (`Δθ = 0`).

![ANA-ECC architecture](paper/figures/f01_architecture.svg)

![Dense model vs. ANA-ECC](paper/figures/f02_dense_vs_ana.svg)

### Anatomy of a knowledge atom and the filament protocol

![Knowledge atom](paper/figures/f03_atom.svg)

![Filament packet protocol](paper/figures/f04_filament.svg)

### The empty cognitive core and its supervisory rings

![Core inference loop](paper/figures/f05_loop.svg)

![Supervisory rings and diagnostic states](paper/figures/f08_rings.svg)

### Contributions of version 0.3

1. **A critical review of concept 0.1.** It covers 12 items, each with a correction. For example, `ΔP = 0` is true by definition and proves nothing, and `S₀ = ∅` mixes two different claims. The causal formula `Δⱼ` is circular, and a weighted check score lets a failed critical check be outvoted.
2. **Knowledge parity checks and syndrome decoding.** Redundant relations between atoms act as parity checks, so a fault can be located without knowing the fix. A single fault per entity is uniquely identifiable **iff** the columns of the atom–relation incidence matrix `H` are distinct and non-zero (Proposition 2).
3. **A faithfulness–robustness identity** (Proposition 3). No reasoner can, using its weights alone, both follow edited atoms and resist retrieval errors. Robustness therefore has to come from verification outside the reasoner.
4. **A runnable prototype and eleven experiments** (ten scripted functions; E4 and E6 are measured inside E3), with five seeds except the density sweep (three) and the scaling timing run E10 (one).

![Syndrome decoding](paper/figures/f06_syndrome.svg)

![Repair transaction](paper/figures/f07_transaction.svg)

![Counterfactual atom training and the KEI probe](paper/figures/f10_counterfactual.svg)

![Two learning paths](paper/figures/f09_learning.svg)

### Main results

| Measure | Result |
|---|---|
| Routing accuracy on unseen phrasings (top-1) | 98.1 ± 2.0% |
| Exact localization, 1,000 faults among 16,007 atoms | 85.1 ± 2.6% |
| Precision: syndrome decoding vs. participation blame | 93.5% vs. 29.5% |
| Faulty atoms restored | 86.2 ± 2.7% |
| Wrong repairs committed (any atom with a committed repair that differs from its true value, all runs and densities) | 0 |
| Answers of untouched entities unchanged (implementation sanity check) | 100% |
| Silent wrong answers: no ring → reasoning ring | 9.5% → 0% |
| Two-hop KEI: noisy-trained → counterfactual training | 0.34 → 1.00 |
| Noisy-trained Bn: follows wrong retrieval / follows edits / robustness | 0.351 / 0.344 / 0.179 |
| Redundancy × density (E11): single-fault decoder error on identifiable atoms | 0 in all 250 measured cells |
| E11 at 1,000 faults: exact localization, all six relations vs. without R3 | 84.5% vs. 86.6% |
| Decoding 400,007 atoms | 0.76–1.54 s (linear; timing varies between runs) |

![KEI results](paper/figures/c01_kei.svg)
![Localization](paper/figures/c02_localization.svg)
![Ring ablation and repair](paper/figures/c03_ring_repair.svg)
![Fault density sweep](paper/figures/c04_density.svg)
![Parametric edit collateral](paper/figures/c05_parametric.svg)
![Continual updates and scaling](paper/figures/c06_continual_scaling.svg)

### Changes since the Zenodo v0.3 release (2026-11-29)

The repository now contains corrections that are **not yet in the Zenodo record** (DOI 10.5281/zenodo.24635574). They came from a self-review of the published version:

- **New measurement, E3/E3b:** `wrong_commits_any` counts every atom (faulty or not) carrying a committed repair whose value differs from the truth. The old metric only checked non-faulty atoms. Result: 0 in all runs and densities, so the "no wrong commits" claim is now actually measured.
- **New measurement, E2:** robustness probe (wrong retrieved atom, unchanged truth). Bn follows the wrong atom 0.351 ± 0.025 of the time, matching its KEI of 0.344, and returns the truth 0.179 ± 0.016 of the time. Every faithful setting has robustness 0.0. Proposition 3 was previously stated as "observed" without this measurement.
- **Changed number:** the new probe draws from the same random generator before the two-hop probe, so Bn two-hop KEI moved from 0.352 ± 0.023 to 0.345 ± 0.027.
- **Softened claims:** the "100% unchanged" result is now described as a sanity check, not independent evidence for Proposition 1. E8 now states that the projected editor applied 0% of edits at N ≥ 512 (its perfect retention there comes from refusing edits), and the isolation limit is N − edits ≥ d (N ≥ 356), not "N ≈ 2d". The seed counts per experiment are stated exactly. Timings are given as ranges because they vary between runs.
- **New experiment, E11 (Section 7.7):** all 63 relation subsets × 5 fault densities × 3 seeds, separating structural coverage (zero, shared or distinct column of H) from decoder error. Proposition 2 holds in every measured cell. Unexpectedly, the five relations without R3 are still fully identifiable and localize better than all six (86.6 ± 0.3% vs. 84.5 ± 0.7% at 1,000 faults), so redundancy beyond identifiability is not free.
- **Editorial:** Definition 2 renumbered to Definition 1. Concept 0.2 is now defined. References are sorted alphabetically, with every citation renumbered.
- **References:** all 50 were rechecked: 40 arXiv IDs against the arXiv API (title, first author, year), 7 journal articles by DOI against Crossref (volume, issue, pages), and 3 standard books.
- A full independent rerun reproduced every non-timing value exactly (0 differences). Timings vary between runs (ring latency 13.5 → 24.9 µs; ratio 6.4–6.9), so the paper gives timing ranges.
- `paper/build/verify_numbers.py` now also asserts the new metrics and no longer checks run-dependent timings. PDFs rebuilt.

### Limitations, stated plainly

- **Synthetic, small-scale experiments.** They test whether the mechanisms work as specified. They do not test performance against large language models.
- **High fault density.** Localization falls to 43.5% when 25% of atoms are corrupted.
- **Consistent poisoning.** Poison that keeps every relation consistent passes the consistency gate 100% of the time.
- **No large-model validation yet.** The decisive next test is KEI on a 1B-parameter model.

### Reproduce

The prototype requires Python 3.11 or later and NumPy. It runs on a CPU in about six minutes.

```bash
pip install numpy
cd experiments
python run_all.py                  # writes results/results.json
cd ../paper/build
python figures.py                  # engineering diagrams  -> paper/figures/f*.svg
python charts.py                   # result charts         -> paper/figures/c*.svg
python verify_numbers.py           # checks every number quoted in both papers
```

### Repository layout

```
experiments/anaecc/   atoms · relations · world · engine · diagnosis · repair · reasoner · router · parametric
experiments/run_all.py, results/results.json
paper/                EN + AR papers (HTML, PDF), figures/
paper/build/          figure, chart and number-verification scripts
```

---

<div dir="rtl">

## العربية

### ما هي ANA-ECC؟

تحتفظ الشبكات العصبية الكثيفة بمعظم ما تعرفه داخل أوزان مشتركة. لذلك يصعب العثور على معلومة خاطئة واحدة، وإصلاحها كثيراً ما يربك معلومات أخرى. تنطلق ANA-ECC من الاتجاه المعاكس:

- **الذرات المعرفية.** تُخزَّن المعرفة الصريحة في سجلات صغيرة قابلة للعنونة والإصدار والتحقق والإصلاح.
- **التنظيم.** تُجمع الذرات في **أنوية معرفية** (فروع التخصص)، وتُجمع الأنوية في **بلوكات معرفية** (التخصصات).
- **النواة الإدراكية الفارغة.** مستدِل قابل للتدريب يبدأ كل مهمة بمساحة عمل فارغة، ويستدعي الذرات عبر **الشعيرات**. تنقل الشعيرات حزماً مسجَّلة، فتحمل كل إجابة أثراً بإصدارات الذرات التي أنتجتها.
- **الحلقات الرقابية.** تمر الإجابات ببوابة تحقق وبهذه الحلقات قبل قبولها.
- **الإصلاح.** تُصلَح الأخطاء **بمعاملة ذرية** تنتهي باعتماد أو تراجع، ولا تغيّر معاملات المستدِل.

### إسهامات الإصدار 0.3

1. **مراجعة نقدية للتصور 0.1** في 12 بنداً، لكل بند تصحيحه.
2. **فحوص التكافؤ المعرفية وفك المتلازمة.** يمكن تمييز الخطأ المفرد في كل كيان إذا وفقط إذا كانت أعمدة مصفوفة الوقوع متمايزة وغير صفرية.
3. **متطابقة الوفاء والمتانة.** المستدِل لا يستطيع بأوزانه وحدها أن يتبع التعديلات وأن يقاوم أخطاء الاسترجاع معاً، فيجب أن تأتي المتانة من التحقق.
4. **نموذج أولي قابل للتشغيل وإحدى عشرة تجربة** (عشر دوال؛ E4 وE6 تُقاسان داخل E3)، بخمس بذور عدا مسح الكثافة (ثلاث) وتجربة التوقيت E10 (بذرة واحدة).

### أبرز النتائج

| المقياس | النتيجة |
|---|---|
| دقة التوجيه على صياغات غير مرئية | 98.1 ± 2.0% |
| التحديد الدقيق لألف خطأ بين 16,007 ذرة | 85.1 ± 2.6% |
| دقة الاتهام: فك المتلازمة مقابل اتهام المشاركين | 93.5% مقابل 29.5% |
| ذرات أُعيدت إلى قيمتها الصحيحة | 86.2 ± 2.7% |
| إصلاحات خاطئة معتمدة (أي ذرة عليها إصلاح معتمد تختلف عن قيمتها الحقيقية، في كل التشغيلات والكثافات) | 0 |
| الإجابات الخاطئة الصامتة: بلا حلقة ← مع الحلقة | 9.5% ← 0% |
| مؤشر KEI ثنائي القفزة: تدريب مشوَّش ← تدريب معاكس | 0.34 ← 1.00 |
| Bn المشوَّش: يتبع الاسترجاع الخاطئ / يتبع التعديل / المتانة | 0.351 / 0.344 / 0.179 |
| التكرار × الكثافة (E11): خطأ المفكك للخطأ الواحد على الذرات القابلة للتمييز | 0 في كل الخلايا المقيسة (250) |
| E11 عند 1,000 خطأ: التحديد الدقيق، العلاقات الست مقابل بدون R3 | 84.5% مقابل 86.6% |
| فك 400,007 ذرة | 0.76–1.54 ثانية (خطي؛ يتفاوت التوقيت بين التشغيلات) |

### التغييرات منذ إصدار Zenodo 0.3 (2026-11-29)

يحتوي المستودع الآن على تصحيحات **غير موجودة بعد في سجل Zenodo** (DOI 10.5281/zenodo.24635574)، جاءت من مراجعة ذاتية للنسخة المنشورة:

- **قياس جديد في E3/E3b:** المقياس `wrong_commits_any` يعدّ كل ذرة، معطوبة أو سليمة، عليها إصلاح معتمد وقيمتها تختلف عن الحقيقة. المقياس القديم كان يفحص الذرات السليمة فقط. النتيجة 0 في كل التشغيلات والكثافات.
- **قياس جديد في E2:** اختبار المتانة (ذرة مسترجعة خاطئة والحقيقة ثابتة). يتبع Bn الذرة الخاطئة بنسبة 0.351 ± 0.025، وهي تطابق مؤشره KEI البالغ 0.344، ويعيد الحقيقة بنسبة 0.179 ± 0.016. والإعدادات الوفية كلها متانتها 0.0.
- **رقم تغيّر:** يسحب الاختبار الجديد أرقاماً من مولّد الأرقام العشوائية نفسه قبل اختبار القفزتين، فتغيّر KEI ثنائي القفزة لـ Bn من 0.352 ± 0.023 إلى 0.345 ± 0.027.
- **ادعاءات خُففت:** نتيجة «100% بلا تغيير» صارت فحص سلامة لا دليلاً مستقلاً. وفي E8 طبّق المحرر المسقَط 0% من التعديلات عند N ≥ 512، وحد العزل هو N − edits ≥ d. وعدد البذور مذكور بدقة، والتوقيت كمدى.
- **تجربة جديدة E11 (القسم 7.7):** كل المجموعات الفرعية للعلاقات (63) × 5 كثافات × 3 بذور، تفصل التغطية البنيوية (عمود صفري أو مشترك أو متمايز في H) عن خطأ المفكك. القضية 2 تصمد في كل خلية مقيسة. وبشكل غير متوقع تبقى العلاقات الخمس بدون R3 قابلة للتمييز كلها، وتحدد أفضل من الست (86.6 ± 0.3% مقابل 84.5 ± 0.7% عند 1,000 خطأ).
- **تحرير:** صار «التعريف 2» هو «التعريف 1»، وعُرّف التصور 0.2، ورُتبت المراجع أبجدياً مع إعادة ترقيم كل الإحالات.
- **المراجع:** أُعيد فحص الخمسين كلها: 40 عبر arXiv API، و7 مقالات بالـ DOI عبر Crossref، و3 كتب معروفة.
- أعيد بناء ملفات PDF.

### الحدود

- **تجارب اصطناعية وصغيرة.** تختبر هل تعمل الآليات كما وُصفت، ولا تقارن الأداء بنماذج اللغة الكبيرة.
- **كثافة الأخطاء العالية.** ينخفض التحديد إلى 43.5% حين يفسد ربع الذرات.
- **التسميم المتسق.** التسميم الذي يحافظ على اتساق كل العلاقات يعبر بوابة الاتساق دائماً.
- **لا تحقق على نموذج كبير بعد.** الاختبار الحاسم التالي هو قياس KEI على نموذج بمليار معامل.

الرسومات الهندسية والمخططات في القسم الإنجليزي أعلاه مشتركة بين الورقتين. التسميات داخل الرسوم إنجليزية تقنية، والشروح مترجمة في الورقة العربية.

</div>

---

## License · الترخيص

Copyright © 2026 Abdulrahman AL-Doshi.

Everything in this repository (papers, figures, code and data) is licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE).

جميع محتويات المستودع (الورقتان والرسومات والكود والبيانات) مرخّصة بترخيص المشاع الإبداعي، نَسب المصنَّف 4.0 دولي (CC BY 4.0).

## Citation · الاستشهاد

```bibtex
@misc{aldoshi2026anaecc,
  author = {AL-Doshi, Abdulrahman},
  title  = {ANA-ECC: Knowledge-Empty Reasoners over Addressable, Repairable Knowledge Atoms},
  year   = {2026},
  note   = {Version 0.3, preprint},
  publisher = {Zenodo},
  doi    = {10.5281/zenodo.24635574},
  url    = {https://doi.org/10.5281/zenodo.24635574}
}
```
