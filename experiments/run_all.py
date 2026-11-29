"""تشغيل كل تجارب ANA-ECC Prototype 0.3 وحفظ النتائج في results/results.json.

الاستخدام:  python run_all.py            (كل التجارب، 5 بذور)
"""
import json
import random
import statistics
import sys
import time
from pathlib import Path

import numpy as np

from anaecc import diagnosis, engine, parametric, reasoner, repair, router, world
from anaecc.relations import (ENTITY_VARS, REL_IDS, eq_atom_id, evaluate, truth,
                              var_atom_id)

SEEDS = [1, 2, 3, 4, 5]
OUT = Path(__file__).parent / "results"


def ms(xs):
    xs = [x for x in xs if x == x]
    if not xs:
        return {"mean": None, "sd": None}
    return {"mean": statistics.fmean(xs), "sd": statistics.stdev(xs) if len(xs) > 1 else 0.0,
            "min": min(xs), "max": max(xs)}


def agg(rows):
    return {k: ms([r[k] for r in rows]) for k in rows[0]}


# ---------------------------------------------------------------- E1
def e1_routing():
    return agg([router.train_eval(s) for s in SEEDS])


# ---------------------------------------------------------------- E2
def e2_emptiness():
    res = {}
    modes = [("A", "A", {}), ("B", "B", {}), ("Bn", "Bn", {}), ("C25", "C", {"rho": 0.25}),
             ("C50", "C", {"rho": 0.5}), ("C90", "C", {"rho": 0.9}),
             ("Cn50", "Cn", {"rho": 0.5}), ("Cn80", "Cn", {"rho": 0.8})]
    only = set(sys.argv[2:]) if len(sys.argv) > 2 and sys.argv[1] == "E2only" else None
    for name, mode, kw in modes:
        if only and name not in only:
            continue
        rows = []
        for s in SEEDS:
            rng = np.random.default_rng(100 + s)
            w = reasoner.World(rng)
            m = reasoner.train(w, mode, rng, **kw)
            if mode == "A":
                rows.append(reasoner.evaluate_parametric_edit(w, m, rng))
            else:
                rows.append(reasoner.evaluate_kei(w, m, rng))
        res[name] = agg(rows)
        print("  E2", name, {k: round(v["mean"], 3) for k, v in res[name].items()}, flush=True)
    return res


# ---------------------------------------------------------------- E3/E4/E6
def tasks_eval(store, truth_snap, n_ent, ring):
    ok = silent = abstain = 0
    checks = 0
    t0 = time.perf_counter()
    for e in range(n_ent):
        for task, rid in engine.TASKS.items():
            y, _, c = engine.answer(store, e, task, ring=ring)
            checks += c
            lhs = store.value(eq_atom_id(rid))["lhs"]
            y_true = truth_snap[var_atom_id(e, lhs)]
            if y is None:
                abstain += 1
            elif engine.is_correct(y, y_true):
                ok += 1
            else:
                silent += 1
    n = n_ent * len(engine.TASKS)
    return {"acc": ok / n, "silent_error": silent / n, "abstain": abstain / n,
            "checks_per_query": checks / n, "us_per_query": 1e6 * (time.perf_counter() - t0) / n}


def localization_and_repair(seed, n_ent=2000, n_faults=1000):
    rng = random.Random(seed)
    store, snap = world.build_world(n_ent, seed)
    n_atoms = len(store)
    faulty = world.inject_entity_faults(store, n_ent, n_faults, rng)
    before_ring = tasks_eval(store, snap, n_ent, ring=True)
    before_noring = tasks_eval(store, snap, n_ent, ring=False)

    t0 = time.perf_counter()
    g_sus, local = diagnosis.diagnose(store, n_ent)
    t_diag = time.perf_counter() - t0
    exact = inset = 0
    cand_sizes, flagged = [], set()
    for e, covers in local.items():
        atoms = set().union(*map(set, covers)) if covers else set()
        flagged |= atoms
        cand_sizes.append(len(covers))
    for aid in faulty:
        e = int(aid.split("-")[1][1:])
        covers = local.get(e, [])
        if len(covers) == 1 and aid in covers[0]:
            exact += 1
        if any(aid in c for c in covers):
            inset += 1
    blamed = diagnosis.participation_blame(store, n_ent)
    # إصلاح
    stats = {"committed": 0, "rolled_back": 0}
    clean_probe = [e for e in range(n_ent) if e not in local]
    probe_before = {(e, t): engine.compute(store, e, t) for e in clean_probe for t in engine.TASKS}
    t0 = time.perf_counter()
    for e, covers in local.items():
        repair.repair_entity(store, e, covers, stats)
    t_rep = time.perf_counter() - t0
    restored = sum(abs(store.value(a) - snap[a]) <= 1e-9 * abs(snap[a]) for a in faulty)
    wrong_repairs = sum(1 for a in store.ids()
                        if a not in faulty and store.get(a).history
                        and store.value(a) != snap[a])
    # أي ذرة (معطوبة أو سليمة) عليها إصلاح مُلتزَم وقيمتها النهائية ليست الحقيقة
    def _repaired(a):
        return any(h[2] == "repair" for h in store.get(a).history)
    wrong_commits_any = sum(1 for a in store.ids() if _repaired(a)
                            and abs(store.value(a) - snap[a]) > 1e-9 * abs(snap[a]))
    probe_after = {k: engine.compute(store, *k) for k in probe_before}
    unchanged = sum(probe_before[k] == probe_after[k] for k in probe_before) / len(probe_before)
    after_ring = tasks_eval(store, snap, n_ent, ring=True)
    after_noring = tasks_eval(store, snap, n_ent, ring=False)
    faulty_ents = {int(a.split("-")[1][1:]) for a in faulty}
    multi = sum(1 for e in faulty_ents
                if sum(var_atom_id(e, v) in faulty for v in ENTITY_VARS) > 1)
    return {
        "atoms_total": n_atoms, "atoms_after": len(store), "faults": n_faults,
        "entities_with_multi_faults": multi,
        "detected_entities": len(local) / len(faulty_ents),
        "loc_exact": exact / n_faults, "loc_inset": inset / n_faults,
        "mean_candidates": statistics.fmean(cand_sizes) if cand_sizes else 0,
        "flag_precision": len(flagged & faulty) / max(len(flagged), 1),
        "blame_precision": len(blamed & faulty) / max(len(blamed), 1),
        "blame_recall": len(blamed & faulty) / n_faults,
        "blame_size": len(blamed),
        "repair_restored": restored / n_faults,
        "wrong_repairs": wrong_repairs, "wrong_commits_any": wrong_commits_any,
        "tx_committed": stats["committed"], "tx_rolled_back": stats["rolled_back"],
        "unaffected_unchanged": unchanged,
        "acc_before_ring": before_ring["acc"], "silent_before_ring": before_ring["silent_error"],
        "abstain_before_ring": before_ring["abstain"],
        "acc_before_noring": before_noring["acc"], "silent_before_noring": before_noring["silent_error"],
        "acc_after_ring": after_ring["acc"], "silent_after_ring": after_ring["silent_error"],
        "acc_after_noring": after_noring["acc"], "silent_after_noring": after_noring["silent_error"],
        "checks_per_query": before_ring["checks_per_query"],
        "us_query_ring": before_ring["us_per_query"], "us_query_noring": before_noring["us_per_query"],
        "diag_seconds": t_diag, "repair_seconds": t_rep,
        "global_false_alarm": len(g_sus),
    }


def e3_local():
    rows = []
    for s in SEEDS:
        r = localization_and_repair(s)
        print("  E3 seed", s, "exact", round(r["loc_exact"], 3), "restored",
              round(r["repair_restored"], 3), flush=True)
        rows.append(r)
    return agg(rows)


def e3_fault_density():
    out = {}
    for f in [100, 250, 500, 1000, 2000, 4000]:
        rows = [localization_and_repair(s, n_ent=2000, n_faults=f) for s in SEEDS[:3]]
        out[str(f)] = {k: ms([r[k] for r in rows]) for k in
                       ("loc_exact", "loc_inset", "repair_restored", "acc_after_ring",
                        "silent_after_ring", "silent_after_noring", "wrong_repairs", "wrong_commits_any")}
        print("  E3 density", f, round(out[str(f)]["loc_exact"]["mean"], 3), flush=True)
    return out


# ---------------------------------------------------------------- E5
def e5_global():
    out = {}
    targets = ["PHY-CON-g"] + [eq_atom_id(r) for r in REL_IDS]
    for aid in targets:
        ok = rep = 0
        for s in SEEDS:
            rng = random.Random(1000 + s)
            store, snap = world.build_world(1000, s)
            world.inject_entity_faults(store, 1000, 100, rng)
            world.inject_global_fault(store, aid, rng)
            g_sus, local = diagnosis.diagnose(store, 1000)
            ok += g_sus == [aid]
            if g_sus == [aid]:
                clean = [e for e in range(1000) if e not in local]
                st = {"committed": 0, "rolled_back": 0}
                repair.repair_global(store, aid, clean, st)
                v, t = store.value(aid), snap[aid]
                rep += (abs(v - t) < 1e-9 * t) if aid == "PHY-CON-g" else \
                       (abs(v["coef"] - t["coef"]) < 1e-9 * t["coef"])
        out[aid] = {"identified": ok / len(SEEDS), "repaired": rep / len(SEEDS)}
        print("  E5", aid, out[aid], flush=True)
    return out


# ---------------------------------------------------------------- E7
def e7_poisoning(n_ent=1000, n_prop=3000):
    rows = []
    for s in SEEDS:
        rng = random.Random(2000 + s)
        store, snap = world.build_world(n_ent, s)
        acc = {"genuine": [0, 0], "naive": [0, 0], "adaptive": [0, 0]}
        for _ in range(n_prop):
            e = rng.randrange(n_ent)
            kind = rng.choice(list(acc))
            cur = {v: store.value(var_atom_id(e, v)) for v in ENTITY_VARS}
            if kind == "genuine":       # تغيّر حقيقي في العالم: سرعة جديدة بحزمة متسقة
                t = truth(cur["m"], rng.uniform(0.5, 30), cur["h"])
                bundle = {v: t[v] for v in ("v", "p", "E")}
            elif kind == "naive":       # حقن ذرة واحدة
                v = rng.choice(ENTITY_VARS)
                bundle = {v: cur[v] * world.perturb_factor(rng)}
            else:                       # مهاجم يعرف العلاقات: كتلة مزيفة بحزمة متسقة
                f = world.perturb_factor(rng)
                bundle = {v: cur[v] * f for v in ("m", "p", "W", "E", "U")}
            for v, val in bundle.items():
                store.replace(var_atom_id(e, v), val, "proposal")
            passed = all(evaluate(store, e, r)[0] for r in REL_IDS)
            acc[kind][1] += 1
            acc[kind][0] += passed
            if not passed or kind != "genuine":   # المقبول من الهجمات يُزال لاحقاً للقياس فقط
                for v in reversed(list(bundle)):
                    store.rollback(var_atom_id(e, v))
        rows.append({k: a / max(n, 1) for k, (a, n) in acc.items()})
    return agg(rows)


# ---------------------------------------------------------------- E8
def e8_parametric(d=256, n_edits=100, tol=0.05):
    out = {}
    for n in [64, 128, 192, 240, 320, 512, 1024]:
        rows = []
        for s in SEEDS:
            rng = np.random.default_rng(3000 + s)
            K = rng.normal(size=(n, d)); K /= np.linalg.norm(K, axis=1, keepdims=True)
            Y = rng.uniform(0, 1, size=(n, 1))
            res = {}
            for method in ("rank_one", "projected"):
                mem = parametric.LinearMemory(K, Y)
                pre = mem.recall()
                recall_ok = float((np.abs(pre - Y) < tol).mean())
                edited = rng.choice(n, min(n_edits, n // 2), replace=False)
                others = np.setdiff1d(np.arange(n), edited)
                basis = parametric.orthonormal_basis(K[others]) if method == "projected" else None
                done = 0
                for i in edited:
                    tgt = np.array([rng.uniform(0, 1)])
                    if method == "rank_one":
                        mem.edit_rank_one(i, tgt); done += 1
                    else:
                        done += mem.edit_projected(i, tgt, basis)
                post = mem.recall()
                res[method + "_retention"] = float((np.abs(post[others] - pre[others]) < tol).mean())
                res[method + "_edit_applied"] = done / len(edited)
                res["recall_ok"] = recall_ok
            rows.append(res)
        out[str(n)] = agg(rows)
        print("  E8 N", n, {k: round(v["mean"], 3) for k, v in out[str(n)].items()}, flush=True)
    return out


# ---------------------------------------------------------------- E9
def e9_continual(n_ent=2000, rounds=10):
    rows = []
    for s in SEEDS:
        rng = random.Random(4000 + s)
        store, snap = world.build_world(n_ent, s)
        curve = []
        for _ in range(rounds):
            world.inject_entity_faults(store, n_ent, 100, rng)
            for _ in range(100):        # تحديثات حقيقية متسقة تُكتب مباشرة (لا تمر بفحص البوابة في هذه التجربة)
                e = rng.randrange(n_ent)
                cur = {v: snap[var_atom_id(e, v)] for v in ENTITY_VARS}
                t = truth(cur["m"], rng.uniform(0.5, 30), cur["h"])
                for v in ("v", "p", "E"):
                    store.replace(var_atom_id(e, v), t[v], "update")
                    snap[var_atom_id(e, v)] = t[v]
            _, local = diagnosis.diagnose(store, n_ent)
            st = {"committed": 0, "rolled_back": 0}
            for e, covers in local.items():
                repair.repair_entity(store, e, covers, st)
            r = tasks_eval(store, snap, n_ent, ring=True)
            curve.append({"acc": r["acc"], "silent": r["silent_error"]})
        rows.append(curve)
    return [{"round": i + 1,
             "acc": ms([rw[i]["acc"] for rw in rows]),
             "silent": ms([rw[i]["silent"] for rw in rows])} for i in range(rounds)]


# ---------------------------------------------------------------- E10
def e10_scaling():
    out = []
    for n in [1000, 5000, 20000, 50000]:
        rng = random.Random(7)
        store, snap = world.build_world(n, 7)
        world.inject_entity_faults(store, n, n // 2, rng)
        t0 = time.perf_counter()
        diagnosis.diagnose(store, n)
        t = time.perf_counter() - t0
        raw = sum(8 for _ in store.ids())
        out.append({"entities": n, "atoms": len(store), "diag_seconds": t,
                    "us_per_atom": 1e6 * t / len(store), "raw_value_bytes": raw})
        print("  E10", out[-1], flush=True)
    return out


# ---------------------------------------------------------------- E11
def column_classes(rels):
    """يصنّف كل متغير كيان حسب عموده في H المقيّدة: undetectable / ambiguous / identifiable."""
    sig = diagnosis.restricted_signatures(rels)
    cols = {v: frozenset(sig[v]) for v in ENTITY_VARS}
    out = {}
    for v, c in cols.items():
        if not c:
            out[v] = "undetectable"
        elif sum(c == d for d in cols.values()) > 1:
            out[v] = "ambiguous"
        else:
            out[v] = "identifiable"
    return out


def e11_redundancy(n_ent=2000, densities=(100, 500, 1000, 2000, 4000), seeds=SEEDS[:3]):
    """تغيير التكرار (أي العلاقات متاحة) مع كثافة الأخطاء معاً، لفصل التغطية عن خطأ المفكك."""
    from itertools import combinations
    subsets = [c for k in range(1, len(REL_IDS) + 1) for c in combinations(REL_IDS, k)]
    out = {}
    for f in densities:
        per = {c: [] for c in subsets}
        for s in seeds:
            rng = random.Random(5000 + s)
            store, snap = world.build_world(n_ent, s)
            faulty = world.inject_entity_faults(store, n_ent, f, rng)
            ent_faults = {}
            for a in faulty:
                ent_faults.setdefault(int(a.split("-")[1][1:]), []).append(a)
            for c in subsets:
                cls = column_classes(c)
                _, local = diagnosis.diagnose(store, n_ent, rels=c)
                n = {"identifiable": 0, "ambiguous": 0, "undetectable": 0}
                exact = exact_id = single_id = single_id_ok = 0
                for a in faulty:
                    e, v = int(a.split("-")[1][1:]), a.split("-")[2]
                    n[cls[v]] += 1
                    covers = local.get(e, [])
                    ok = len(covers) == 1 and a in covers[0]
                    exact += ok
                    if cls[v] == "identifiable":
                        exact_id += ok
                        if len(ent_faults[e]) == 1:
                            single_id += 1
                            single_id_ok += ok
                per[c].append({
                    "identifiable": n["identifiable"] / f, "ambiguous": n["ambiguous"] / f,
                    "undetectable": n["undetectable"] / f, "loc_exact": exact / f,
                    "loc_exact_given_identifiable": exact_id / max(n["identifiable"], 1),
                    # بلا كيانات أحادية الخطأ قابلة للتمييز لا يوجد قياس: NaN تُستبعد في التجميع
                    "decoder_error_single_identifiable":
                        1 - single_id_ok / single_id if single_id else float("nan")})
        for c, rows in per.items():
            out["+".join(c) + "|" + str(f)] = agg(rows)
        full = out["+".join(REL_IDS) + "|" + str(f)]
        print("  E11 faults", f, "full loc_exact", round(full["loc_exact"]["mean"], 3), flush=True)
    return out


def main():
    OUT.mkdir(exist_ok=True)
    only = set(sys.argv[1:])
    res = {}
    path = OUT / "results.json"
    if path.exists():
        res = json.loads(path.read_text())
    if sys.argv[1:2] == ["E2only"]:
        res.setdefault("E2_emptiness", {}).update(e2_emptiness())
        path.write_text(json.dumps(res, indent=1, ensure_ascii=False))
        return
    plan = [("E1_routing", e1_routing), ("E2_emptiness", e2_emptiness),
            ("E3_localization_repair", e3_local), ("E3b_fault_density", e3_fault_density),
            ("E5_global_faults", e5_global), ("E7_poisoning", e7_poisoning),
            ("E8_parametric", e8_parametric), ("E9_continual", e9_continual),
            ("E10_scaling", e10_scaling), ("E11_redundancy_density", e11_redundancy)]
    for name, fn in plan:
        if only and name.split("_")[0] not in only:
            continue
        print(name, flush=True)
        t0 = time.perf_counter()
        res[name] = fn()
        res[name + "_seconds"] = time.perf_counter() - t0
        path.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print("done")


if __name__ == "__main__":
    main()
