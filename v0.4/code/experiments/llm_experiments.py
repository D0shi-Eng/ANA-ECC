"""تجارب النموذج الحقيقي (Llama-3.2 1B و3B مجمّدان، Δθ = 0) على معرفة مختلقة.

  E17  اكتساب المعرفة: مغلق / RAG مسطح / ANA-ECC (DBAM + DCW) — 1B مقابل 3B
  E18  تحديث المعرفة وتراجعها دون أي تدريب، مع قياس الأثر الجانبي
  E19  تحديد موقع الذرات الخاطئة عبر الأثر τ وتصحيحها
  E20  الاستدلال متعدد القفزات عبر علاقات الذرات (اتباع العناوين)
الناتج: v0.4/results/v04_llm.json
"""
import json
import random
import shutil
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(Path(__file__).parent))

from dbam import world  # noqa: E402
from dbam.knowledge import Knowledge, norm_text  # noqa: E402
from dbam.memory import AtomicMemory  # noqa: E402
from dbam.routing import HierarchicalRouter, featurize  # noqa: E402
from dbam.workspace import Workspace  # noqa: E402
from llm_client import PowerMeter, generate  # noqa: E402

OUT = ROOT.parent / "results" / "v04_llm.json"
M1, M3 = "llama3.2:1b", "llama3.2:3b"
SEEDS = [1, 2, 3]
N_Q = 300
K_RAG = 7   # نفس ميزانية الذرات التي قد تستدعيها الخلية الفارغة (حتى 7)


def prompt(q, atoms):
    if not atoms:
        return f"Answer with only the value, no explanation.\nQuestion: {q}\nAnswer:"
    lines = "\n".join(f"- {a.subject} | {a.relation} | {a.value}" for a in atoms)
    return ("Use only these knowledge atoms. Answer with only the value, no explanation.\n"
            f"{lines}\nQuestion: {q}\nAnswer:")


def correct(resp, value):
    return norm_text(str(value)) in norm_text(resp)


class FlatRAG:
    """خط أساس: استرجاع top-k بجيب التمام على كل الذرات (بلا عناوين ولا هرم)."""

    def __init__(self, facts):
        self.facts = list(facts)
        self.X = np.stack([featurize(f"{k.subject} {k.relation} {k.value}") for k in self.facts])

    def update(self, k):
        for i, f in enumerate(self.facts):
            if (f.subject, f.relation) == (k.subject, k.relation):
                self.facts[i] = k
                self.X[i] = featurize(f"{k.subject} {k.relation} {k.value}")

    def gather(self, q, k=K_RAG):
        s = self.X @ featurize(q)
        return [self.facts[i] for i in np.argsort(-s)[:k]]


def verify_cell(q, atoms, text):
    """خلية التحقق: تُقبل الإجابة فقط إن طابقت قيمة ذرة في τ تُذكر علاقتها في السؤال؛
    وإلا تُستبدل بقيمة أعمق ذرة مطابقة للعلاقة (أو تُقبل كما هي إن لم توجد)."""
    qn = norm_text(q)
    cands = [a for a in atoms if norm_text(a.relation) in qn and a.relation != "partner"]
    if any(norm_text(str(a.value)) in norm_text(text) for a in cands):
        return text, False
    return (str(cands[-1].value), True) if cands else (text, False)


WS = {}


def ent(q):
    """القارئ الأساسي: كل ذرات الكيان (ومن ثم روابطه) في السياق."""
    return WS["ws"].gather(q, atom_level=False)[0]


def run_condition(model, questions, getter, verify=False):
    rows = []
    with PowerMeter() as pm:
        for q, k_true, expected in questions:
            atoms = getter(q)
            r = generate(model, prompt(q, atoms))
            text, fb = verify_cell(q, atoms, r["text"]) if verify else (r["text"], False)
            rows.append({"ok": correct(text, expected), "ptok": r["prompt_tokens"],
                         "sec": r["seconds"], "n_atoms": len(atoms), "fb": fb})
    if pm.too_hot():
        raise SystemExit("توقف: حرارة GPU ≥ 80°م")
    acc = float(np.mean([r["ok"] for r in rows]))
    return {"acc": acc, "prompt_tokens": float(np.mean([r["ptok"] for r in rows])),
            "sec_per_q": float(np.mean([r["sec"] for r in rows])),
            "atoms_in_context": float(np.mean([r["n_atoms"] for r in rows])),
            "verify_fallback": float(np.mean([r["fb"] for r in rows])),
            "joules": pm.joules(), "joules_per_correct": pm.joules() / max(1, sum(r["ok"] for r in rows)),
            "max_temp_c": pm.max_temp}


def setup(seed):
    facts = world.build(seed, 20)
    rng = random.Random(seed)
    ents = sorted({k.subject for k in facts})
    # روابط للاستدلال متعدد القفزات: (A, partner, B)
    links = []
    for a in rng.sample(ents, 120):
        b = rng.choice([e for e in ents if e != a])
        ka = next(k for k in facts if k.subject == a)
        links.append(Knowledge(a, "partner", b, block=ka.block, cell=ka.cell, stem=ka.stem,
                               source="world"))
    allk = facts + links
    d = Path(tempfile.mkdtemp(prefix="dbam_llm_"))
    m = AtomicMemory(d, k_max=16)
    t = time.perf_counter()
    for k in allk:
        m.acquire(Knowledge(**{**k.__dict__}))
    ingest = time.perf_counter() - t
    tmpl = list(world.QUESTION_TEMPLATES); rng.shuffle(tmpl)
    tr_t, te_t = tmpl[:5], tmpl[5:]
    router = HierarchicalRouter().fit(
        [t_.format(r=k.relation, e=k.subject) for k in allk for t_ in tr_t],
        [(k.block, k.cell, k.stem) for k in allk for _ in tr_t])
    ws = Workspace(m, router)
    qs_facts = rng.sample(facts, N_Q)
    qs = [(rng.choice(te_t).format(r=k.relation, e=k.subject), k, k.value) for k in qs_facts]
    return facts, links, m, ws, FlatRAG(allk), qs, rng, d, ingest


def e17(seed, facts, links, m, ws, rag, qs, rng):
    res = {}
    for model in (M1, M3):
        tag = "1B" if model == M1 else "3B"
        res[f"{tag}_closed"] = run_condition(model, qs, lambda q: [])
        res[f"{tag}_flatRAG"] = run_condition(model, qs, rag.gather)
        res[f"{tag}_flatRAG1"] = run_condition(model, qs, lambda q: rag.gather(q, 1))
        res[f"{tag}_flatRAGverify"] = run_condition(model, qs, rag.gather, verify=True)
        res[f"{tag}_ANAatom"] = run_condition(model, qs, lambda q: ws.gather(q)[0])
        ws.finish()
        res[f"{tag}_ANA"] = run_condition(model, qs, ent)
        ws.finish()
        res[f"{tag}_ANAverify"] = run_condition(model, qs, ent, verify=True)
        ws.finish()
        print("   E17", tag, {k: round(v["acc"], 3) for k, v in res.items() if k.startswith(tag)}, flush=True)
    res["active_peak"] = m.pool.peak
    res["k_max"] = m.pool.k_max
    return res


def e18(seed, facts, links, m, ws, rag, qs, rng):
    upd = qs[:100]
    times = []
    new_vals = {}
    for q, k, _ in upd:
        nk = Knowledge(**{**k.__dict__}); nk.value = world._value(rng) + "u"
        t = time.perf_counter(); out, _ = m.correct(nk); times.append(time.perf_counter() - t)
        assert out == "corrected"
        new_vals[(k.subject, k.relation)] = nk.value
        rag.update(nk)
    q_upd = [(q, k, new_vals[(k.subject, k.relation)]) for q, k, _ in upd]
    q_keep = qs[100:]
    r = {"update_ms_mean": float(np.mean(times) * 1e3), "updates": len(upd),
         "ANA_updated": run_condition(M1, q_upd, ent),
         "ANA_untouched": run_condition(M1, q_keep, ent),
         "RAG_updated": run_condition(M1, q_upd, rag.gather)}
    # التراجع عن 50 تحديثًا: يجب أن تعود الإجابة للقيمة الأصلية
    rb = upd[:50]
    for q, k, _ in rb:
        m.rollback(m.index.find_key(AtomicMemory.key_of(k)))
    r["ANA_after_rollback"] = run_condition(M1, [(q, k, k.value) for q, k, _ in rb],
                                            ent)
    for q, k, _ in rb:      # إعادة الحالة المحدثة للاتساق مع التجارب اللاحقة
        nk = Knowledge(**{**k.__dict__}); nk.value = new_vals[(k.subject, k.relation)]
        m.correct(nk)
    ws.finish()
    return r, new_vals


def e19(seed, facts, links, m, ws, rag, qs, rng, new_vals):
    truth = {(k.subject, k.relation): new_vals.get((k.subject, k.relation), k.value) for k in facts}
    qs = [(q, k, truth[(k.subject, k.relation)]) for q, k, _ in qs]
    bad = rng.sample(qs, 60)
    injected = set()
    for q, k, v in bad:
        wk = Knowledge(**{**k.__dict__}); wk.value = world._value(rng) + "w"
        m.correct(wk)
        injected.add(m.index.find_key(AtomicMemory.key_of(k)))
    traces, wrong = {}, []
    before = []
    for q, k, v in qs:
        atoms, tau, _ = ws.gather(q, atom_level=False)
        r = generate(M1, prompt(q, atoms))
        ok = correct(r["text"], v)
        before.append(ok)
        if not ok:
            wrong.append((q, k, v)); traces[q] = tau
    ws.finish()
    # حلقة تحديد الموقع: افحص ذرات τ فقط مقابل المصدر الموثوق
    flagged, checked = set(), 0
    for q, k, v in wrong:
        for addr, _ver in traces[q]:
            checked += 1
            a = m.read(addr)
            src = truth.get((a.subject, a.relation))
            if src is not None and a.value != src:
                flagged.add(addr); m.index.set_status(addr, "red")
    tp = len(flagged & injected)
    for addr in flagged:     # حلقة التصحيح من المصدر ثم إعادة الاختبار
        a = m.read(addr); a.value = truth[(a.subject, a.relation)]
        m.correct(a)
    after = []
    for q, k, v in qs:
        atoms, _, _ = ws.gather(q, atom_level=False)
        after.append(correct(generate(M1, prompt(q, atoms))["text"], v))
    ws.finish()
    return {"injected": len(injected), "wrong_answers": len(wrong), "flagged": len(flagged),
            "loc_precision": tp / max(1, len(flagged)), "loc_recall": tp / len(injected),
            "atoms_checked": checked, "atoms_total": len(m.index),
            "acc_before": float(np.mean(before)), "acc_after": float(np.mean(after))}


def e20(seed, facts, links, m, ws, rag, qs, rng, new_vals):
    by = {}
    for k in facts:
        by.setdefault(k.subject, []).append(k)
    hops = []
    for ln in rng.sample(links, 100):
        kb = rng.choice(by[ln.value])
        v = new_vals.get((kb.subject, kb.relation), kb.value)
        hops.append((f"What is the {kb.relation} of the partner of the {ln.subject}?", kb, v))
    res = {}
    for model, tag in ((M1, "1B"), (M3, "3B")):
        res[f"{tag}_flatRAG"] = run_condition(model, hops, rag.gather)
        res[f"{tag}_flatRAGverify"] = run_condition(model, hops, rag.gather, verify=True)
        res[f"{tag}_ANAatom"] = run_condition(model, hops, lambda q: ws.gather(q)[0])
        ws.finish()
        res[f"{tag}_ANA"] = run_condition(model, hops, ent)
        ws.finish()
        res[f"{tag}_ANAverify"] = run_condition(model, hops, ent, verify=True)
        ws.finish()
    return res


def main():
    out = json.loads(OUT.read_text()) if OUT.exists() else {}
    for seed in SEEDS:
        if str(seed) in out:
            continue
        t0 = time.perf_counter()
        facts, links, m, ws, rag, qs, rng, d, ingest = setup(seed)
        WS["ws"] = ws
        r = {"atoms": len(m.index), "ingest_s": ingest}
        ctx = (facts, links, m, ws, rag, qs, rng)
        r["E17"] = e17(seed, *ctx)
        r["E18"], new_vals = e18(seed, *ctx)
        print("   E18", {k: (v["acc"] if isinstance(v, dict) else v) for k, v in r["E18"].items()}, flush=True)
        r["E19"] = e19(seed, *ctx, new_vals)
        print("   E19", r["E19"], flush=True)
        r["E20"] = e20(seed, *ctx, new_vals)
        print("   E20", {k: round(v["acc"], 3) for k, v in r["E20"].items()}, flush=True)
        r["seconds"] = time.perf_counter() - t0
        out[str(seed)] = r
        OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False))
        shutil.rmtree(d, ignore_errors=True)
        print("seed", seed, "done", round(r["seconds"]), "s", flush=True)


if __name__ == "__main__":
    main()
