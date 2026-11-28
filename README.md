# ANA-ECC — Atomic Neural Architecture with Empty Cognitive Cores

**Knowledge-Empty Reasoners over Addressable, Repairable Knowledge Atoms**
Architecture, a formal account of fault localization, and a first experimental test — **version 0.3 (November 2026)**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24635573.svg)](https://doi.org/10.5281/zenodo.24635573)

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
4. **A runnable prototype and ten experiments**, each run with five seeds.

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
| Wrong repairs committed | 0 |
| Answers outside repaired traces unchanged | 100% |
| Silent wrong answers: no ring → reasoning ring | 9.5% → 0% |
| Two-hop KEI: noisy-trained → counterfactual training | 0.35 → 1.00 |
| Decoding 400,007 atoms | 0.76 s (linear) |

![KEI results](paper/figures/c01_kei.svg)
![Localization](paper/figures/c02_localization.svg)
![Ring ablation and repair](paper/figures/c03_ring_repair.svg)
![Fault density sweep](paper/figures/c04_density.svg)
![Parametric edit collateral](paper/figures/c05_parametric.svg)
![Continual updates and scaling](paper/figures/c06_continual_scaling.svg)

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
4. **نموذج أولي قابل للتشغيل وعشر تجارب**، كل منها بخمس بذور.

### أبرز النتائج

| المقياس | النتيجة |
|---|---|
| دقة التوجيه على صياغات غير مرئية | 98.1 ± 2.0% |
| التحديد الدقيق لألف خطأ بين 16,007 ذرة | 85.1 ± 2.6% |
| دقة الاتهام: فك المتلازمة مقابل اتهام المشاركين | 93.5% مقابل 29.5% |
| ذرات أُعيدت إلى قيمتها الصحيحة | 86.2 ± 2.7% |
| إصلاحات خاطئة معتمدة | 0 |
| الإجابات الخاطئة الصامتة: بلا حلقة ← مع الحلقة | 9.5% ← 0% |
| مؤشر KEI ثنائي القفزة: تدريب مشوَّش ← تدريب معاكس | 0.35 ← 1.00 |
| فك 400,007 ذرة | 0.76 ثانية (خطي) |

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
