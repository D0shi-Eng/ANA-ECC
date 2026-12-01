"""تجارب ANA-ECC v0.4 على المعالج: E12–E16 (5 بذور). الناتج: v0.4/results/v04_cpu.json

  E12  ثبات الميزانية النشطة مع نمو المعرفة حتى 1e5 ذرة + زمن الاسترجاع مقابل N
  E13  K-DNA: عدم الفقد، نسبة الضغط، كشف قلب البتات، القاعدة مقابل النتائج المشتقة
  E14  منع التكرار AADC مقابل خطين أساسيين (تطابق حرفي / كيان+علاقة دون شروط)
  E15  عدم الفقدان عند انقطاع عشوائي في كل خطوة من الترحيل
  E16  التوجيه الهرمي مقابل المسطح: الدقة والكلفة
"""
import json
import random
import shutil
import statistics
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from dbam import kdna, world  # noqa: E402
from dbam.knowledge import Knowledge  # noqa: E402
from dbam.memory import STEPS, AtomicMemory, Crash  # noqa: E402
from dbam.routing import FlatRouter, HierarchicalRouter  # noqa: E402

OUT = ROOT.parent / "results"
SEEDS = [1, 2, 3, 4, 5]


def ms(xs):
    xs = list(xs)
    return {"mean": statistics.fmean(xs), "sd": statistics.stdev(xs) if len(xs) > 1 else 0.0,
            "min": min(xs), "max": max(xs)}


def agg(rows):
    return {k: ms([r[k] for r in rows]) for k in rows[0]}


def tmpdir():
    return Path(tempfile.mkdtemp(prefix="dbam_"))


# ------------------------------------------------------------------ E12
def e12(seed, n_target=100_000, k_max=64, checkpoints=(1_000, 10_000, 50_000, 100_000)):
    per_stem = n_target // (len(world.stems()) * 3) + 1
    facts = world.build(seed, per_stem)[:n_target]
    d = tmpdir()
    m = AtomicMemory(d, k_max=k_max)
    rng = random.Random(seed)
    curve, t0, addrs = [], time.perf_counter(), []
    for i, k in enumerate(facts, 1):
        addrs.append(m.acquire(k)[1])
        if i in checkpoints:
            sample = rng.sample(addrs, 500)
            t = time.perf_counter()
            for a in sample:
                s = m.recall(a); m.release(s)
            m.pool.drop_recalled()
            recall_us = (time.perf_counter() - t) / len(sample) * 1e6
            f = m.footprint()
            curve.append({"n": i, "active_peak": f["active_peak"], "dormant_bytes": f["dormant_bytes"],
                          "bytes_per_atom": f["dormant_bytes"] / i, "recall_us": recall_us,
                          "ingest_us": (time.perf_counter() - t0) / i * 1e6})
    # حمل استعلامات Zipf: نسبة الإصابة في A⁰ مقابل K_max
    zipf = {}
    w = 1 / np.arange(1, len(addrs) + 1) ** 1.0
    w /= w.sum()
    order = np.random.default_rng(seed).permutation(len(addrs))
    stream = order[np.random.default_rng(seed + 1).choice(len(addrs), 20_000, p=w)]
    for kk in (16, 64, 256, 1024):
        mm = AtomicMemory(d, k_max=kk)
        for j in stream:
            s = mm.recall(addrs[j]); mm.release(s)
        st = mm.pool.stats
        zipf[str(kk)] = st["recall_hits"] / (st["recall_hits"] + st["recall_misses"])
    shutil.rmtree(d, ignore_errors=True)
    return {"curve": curve, "zipf_hit_rate": zipf, "evictions": m.pool.stats["evictions"],
            "migrated": m.stats["migrated"]}


# ------------------------------------------------------------------ E13
def e13(seed, n=20_000, flips=5_000):
    facts = world.build(seed, n // 108 + 1)[:n]
    rng = random.Random(seed)
    raw = sum(len(k.to_canonical()) for k in facts)
    blobs = [kdna.encode(k) for k in facts]
    exact = sum(kdna.decode(b) == k for b, k in zip(blobs, facts)) / n
    zdict = b"".join(k.to_canonical() for k in rng.sample(facts, 200))[-32768:]
    blobs_d = [kdna.encode(k, zdict) for k in facts]
    exact_d = sum(kdna.decode(b, zdict) == k for b, k in zip(blobs_d, facts)) / n
    detected = benign = silent = 0
    for _ in range(flips):
        i = rng.randrange(n)
        b = bytearray(blobs_d[i]); p = rng.randrange(len(b)); b[p] ^= 1 << rng.randrange(8)
        try:
            out = kdna.decode(bytes(b), zdict)
        except Exception:
            detected += 1
            continue
        if out == facts[i]:
            benign += 1      # بت حشو غير مستخدم في تيار deflate: المحتوى سليم فعلًا
        else:
            silent += 1      # فساد صامت — يجب أن يكون صفرًا
    # القاعدة مقابل النتائج المشتقة: جدول ضرب حتى N×N
    rule = Knowledge("multiplication", "rule", "a*b for integers a,b in [1,N]", kind="rule",
                     block="mathematics", cell="numbers", stem="arithmetic")
    rule_bytes = len(kdna.encode(rule))
    derived = {}
    for N in (10, 100, 300):
        db = sum(len(kdna.encode(Knowledge(f"{a}x{b}", "product", a * b, block="mathematics",
                                           cell="numbers", stem="arithmetic")))
                 for a in range(1, N + 1) for b in range(1, N + 1))
        derived[str(N)] = db
    return {"lossless": exact, "lossless_dict": exact_d, "raw_bytes_per_atom": raw / n,
            "kdna_bytes_per_atom": sum(map(len, blobs)) / n,
            "kdna_dict_bytes_per_atom": sum(map(len, blobs_d)) / n,
            "bitflip_detection": detected / flips, "bitflip_benign": benign / flips,
            "bitflip_silent_corruption": silent, "rule_bytes": rule_bytes,
            "derived_bytes": derived}


# ------------------------------------------------------------------ E14
SYN_REL = {"discoverer": "discovered by", "inventor": "invented by", "designer": "designed by"}


def _surface(k, rng):
    s = k.subject
    v = rng.randrange(3)
    s = s.upper() if v == 0 else ("  " + s.replace(" ", "_") if v == 1 else s.lower() + " ")
    return Knowledge(s, k.relation, k.value, block=k.block, cell=k.cell, stem=k.stem)


def e14(seed, n_base=2_000):
    rng = random.Random(seed)
    base = world.build(seed, n_base // 108 + 1)[:n_base]
    stream, truth = [], []   # truth: "dup" | "new" | "conflict" | "condition" | "synonym"
    for k in base:
        stream.append(k); truth.append("new")
    for k in rng.sample(base, 600):
        stream.append(_surface(k, rng)); truth.append("dup")
    for k in rng.sample(base, 200):
        stream.append(Knowledge(k.subject, k.relation, k.value, conditions=("before 1990",),
                                block=k.block, cell=k.cell, stem=k.stem)); truth.append("condition")
    for k in rng.sample(base, 200):
        stream.append(Knowledge(k.subject, k.relation, k.value + "x", block=k.block, cell=k.cell,
                                stem=k.stem)); truth.append("conflict")
    syn = [k for k in base if k.relation in SYN_REL]
    for k in rng.sample(syn, min(100, len(syn))):
        stream.append(Knowledge(k.subject, SYN_REL[k.relation], k.value, block=k.block, cell=k.cell,
                                stem=k.stem)); truth.append("synonym")
    idx = list(range(len(base), len(stream)))
    rng.shuffle(idx)
    order = list(range(len(base))) + idx

    def run(policy):
        seen, merged = {}, []
        d = tmpdir(); m = AtomicMemory(d) if policy == "aadc" else None
        for i in order:
            k = stream[i]
            if policy == "aadc":
                out, _ = m.acquire(Knowledge(**{**k.__dict__}))
                merged.append((truth[i], out))
            else:
                key = (k.subject, k.relation, k.value) if policy == "exact" else \
                      (k.subject.strip().lower().replace("_", " "), k.relation)
                merged.append((truth[i], "duplicate" if key in seen else "new"))
                seen[key] = 1
        shutil.rmtree(d, ignore_errors=True) if policy == "aadc" else None
        dup_should = {"dup", "synonym"}
        tp = sum(t in dup_should and o == "duplicate" for t, o in merged)
        fp = sum(t not in dup_should and o == "duplicate" for t, o in merged)
        fn = sum(t in dup_should and o != "duplicate" for t, o in merged)
        return {"precision": tp / (tp + fp) if tp + fp else 1.0, "recall": tp / (tp + fn),
                "false_merges": fp,
                "surface_recall": sum(t == "dup" and o == "duplicate" for t, o in merged) / 600,
                "synonym_recall": sum(t == "synonym" and o == "duplicate" for t, o in merged)
                / max(1, truth.count("synonym")),
                "conflicts_flagged": sum(t == "conflict" and o == "conflict" for t, o in merged) / 200,
                "condition_kept_distinct": sum(t == "condition" and o == "new" for t, o in merged) / 200}
    return {p: run(p) for p in ("exact", "key_only", "aadc")}


# ------------------------------------------------------------------ E15
def e15(seed, trials=400):
    rng = random.Random(seed)
    facts = world.build(seed, 10)
    lost = inconsistent = redone = 0
    by_step = {s: 0 for s in STEPS[:-1]}
    for t in range(trials):
        d = tmpdir()
        m = AtomicMemory(d)
        ok = rng.sample(facts, 5)
        for k in ok:
            m.acquire(Knowledge(**{**k.__dict__}))
        victim = rng.choice([k for k in facts if k not in ok])
        correct = rng.random() < 0.3
        if correct:   # انقطاع أثناء تصحيح ذرة موجودة
            victim = Knowledge(**{**ok[0].__dict__}); victim.value += "v2"
        step = rng.choice(STEPS[:-1]); by_step[step] += 1
        m.crash_at = step
        try:
            m.correct(victim) if correct else m.acquire(Knowledge(**{**victim.__dict__}))
        except Crash:
            pass
        m2 = AtomicMemory(d)
        redone += m2.recovered
        for k in ok[1:] + [victim]:
            a = m2.index.find_key(AtomicMemory.key_of(k))
            if a is None or m2.read(a).value != k.value:
                lost += 1
        if m2.journal.pending() or len(m2.index) != 5 + (0 if correct else 1):
            inconsistent += 1
        shutil.rmtree(d, ignore_errors=True)
    return {"trials": trials, "lost": lost, "inconsistent": inconsistent, "redone": redone,
            "by_step": by_step}


# ------------------------------------------------------------------ E16
def e16(seed):
    rng = random.Random(seed)
    facts = world.build(seed, 20)
    tmpl = list(world.QUESTION_TEMPLATES); rng.shuffle(tmpl)
    tr_t, te_t = tmpl[:5], tmpl[5:]
    tr = [(t.format(r=k.relation, e=k.subject), (k.block, k.cell, k.stem)) for k in facts for t in tr_t]
    te = [(t.format(r=k.relation, e=k.subject), (k.block, k.cell, k.stem)) for k in facts for t in te_t]
    te = rng.sample(te, 2000)
    flat = FlatRouter().fit(*zip(*tr)); hier = HierarchicalRouter().fit(*zip(*tr))
    res = {}
    for name, fn in (("flat", lambda q: flat.route(q)), ("hier_beam1", lambda q: hier.route(q, beam=1)),
                     ("hier_beam2", lambda q: hier.route(q, beam=2))):
        t = time.perf_counter()
        outs = [fn(q) for q, _ in te]
        res[name] = {"acc": float(np.mean([o[0][0] == y for o, (_, y) in zip(outs, te)])),
                     "comparisons": float(np.mean([o[1] for o in outs])),
                     "us_per_query": (time.perf_counter() - t) / len(te) * 1e6}
    return res


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    only = set(sys.argv[1:])
    path = OUT / "v04_cpu.json"
    res = json.loads(path.read_text()) if path.exists() else {}
    for name, fn in (("E12", e12), ("E13", e13), ("E14", e14), ("E15", e15), ("E16", e16)):
        if only and name not in only:
            continue
        t = time.perf_counter()
        rows = [fn(s) for s in SEEDS]
        res[name] = {"per_seed": rows, "seconds": time.perf_counter() - t}
        print(name, "done", round(res[name]["seconds"], 1), "s", flush=True)
        path.write_text(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
