"""استخراج كل رقم يظهر في الورقتين من ملفات النتائج — مصدر الحقيقة الوحيد للنص."""
import json
import statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results"


def _load(name):
    p = RES / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def mean(xs):
    return st.fmean(list(xs))


def sd(xs):
    xs = list(xs)
    return st.stdev(xs) if len(xs) > 1 else 0.0


def pct(x, d=1):
    return f"{100 * x:.{d}f}%"


def collect() -> dict:
    cpu, llm, th = _load("v04_cpu.json"), _load("v04_llm.json"), _load("v04_theory.json")
    N = {}
    # ---------------- E12
    r12 = cpu["E12"]["per_seed"]
    last = [r["curve"][-1] for r in r12]
    first = [r["curve"][0] for r in r12]
    N["e12_seeds"] = str(len(r12))
    N["e12_n"] = f"{last[0]['n']:,}"
    N["e12_peak"] = str(max(c["active_peak"] for r in r12 for c in r["curve"]))
    N["e12_mb"] = f"{mean(c['dormant_bytes'] for c in last) / 1e6:.1f}"
    N["e12_bpa"] = f"{mean(c['bytes_per_atom'] for c in last):.0f}"
    N["e12_rec_first"] = f"{mean(c['recall_us'] for c in first):.0f}"
    N["e12_rec_last"] = f"{mean(c['recall_us'] for c in last):.0f}"
    N["e12_ingest_ms"] = f"{mean(c['ingest_us'] for c in last) / 1e3:.1f}"
    for k in ("16", "64", "256", "1024"):
        N[f"e12_hit_{k}"] = pct(mean(r["zipf_hit_rate"][k] for r in r12))
        if th:
            N[f"che_{k}"] = pct(th["che_lru_zipf"][k])
    # ---------------- E13
    r13 = cpu["E13"]["per_seed"]
    N["e13_lossless"] = pct(mean(r["lossless_dict"] for r in r13), 2)
    N["e13_lossless_plain"] = pct(mean(r["lossless"] for r in r13), 2)
    N["e13_raw"] = f"{mean(r['raw_bytes_per_atom'] for r in r13):.0f}"
    N["e13_kdna"] = f"{mean(r['kdna_bytes_per_atom'] for r in r13):.0f}"
    N["e13_dict"] = f"{mean(r['kdna_dict_bytes_per_atom'] for r in r13):.0f}"
    N["e13_ratio"] = f"{mean(r['raw_bytes_per_atom'] for r in r13) / mean(r['kdna_dict_bytes_per_atom'] for r in r13):.1f}"
    N["e13_detect"] = pct(mean(r["bitflip_detection"] for r in r13), 2)
    N["e13_benign"] = pct(mean(r["bitflip_benign"] for r in r13), 2)
    N["e13_silent"] = str(sum(r["bitflip_silent_corruption"] for r in r13))
    N["e13_flips"] = f"{5000 * len(r13):,}"
    N["e13_rule"] = str(r13[0]["rule_bytes"])
    N["e13_derived300"] = f"{r13[0]['derived_bytes']['300'] / 1e6:.1f}"
    N["e13_derived300_ratio"] = f"{r13[0]['derived_bytes']['300'] / r13[0]['rule_bytes']:,.0f}"
    # ---------------- E14
    r14 = cpu["E14"]["per_seed"]
    for p in ("exact", "key_only", "aadc"):
        for m in ("precision", "recall", "surface_recall", "synonym_recall", "conflicts_flagged",
                  "condition_kept_distinct"):
            N[f"e14_{p}_{m}"] = pct(mean(r[p][m] for r in r14))
        N[f"e14_{p}_fm"] = f"{mean(r[p]['false_merges'] for r in r14):.0f}"
    # ---------------- E15
    r15 = cpu["E15"]["per_seed"]
    N["e15_trials"] = f"{sum(r['trials'] for r in r15):,}"
    N["e15_lost"] = str(sum(r["lost"] for r in r15))
    N["e15_incons"] = str(sum(r["inconsistent"] for r in r15))
    N["e15_redone"] = f"{sum(r['redone'] for r in r15):,}"
    # ---------------- E16
    r16 = cpu["E16"]["per_seed"]
    for k in ("flat", "hier_beam1", "hier_beam2"):
        N[f"e16_{k}_acc"] = pct(mean(r[k]["acc"] for r in r16), 2)
        N[f"e16_{k}_cmp"] = f"{mean(r[k]['comparisons'] for r in r16):.0f}"
    # ---------------- E17–E20
    if llm:
        S = list(llm.values())
        g = lambda *p: [_dig(s, p) for s in S]   # noqa: E731
        N["llm_seeds"] = str(len(S))
        N["llm_atoms"] = f"{S[0]['atoms']:,}"
        for m in ("1B", "3B"):
            for c in ("closed", "flatRAG", "flatRAG1", "flatRAGverify", "ANAatom", "ANA", "ANAverify"):
                N[f"e17_{m}_{c}"] = pct(mean(g("E17", f"{m}_{c}", "acc")))
                N[f"e17_{m}_{c}_sd"] = pct(sd(g("E17", f"{m}_{c}", "acc")))
                N[f"e17_{m}_{c}_tok"] = f"{mean(g('E17', f'{m}_{c}', 'prompt_tokens')):.0f}"
                N[f"e17_{m}_{c}_sec"] = f"{1000 * mean(g('E17', f'{m}_{c}', 'sec_per_q')):.0f}"
                N[f"e17_{m}_{c}_jpc"] = f"{mean(g('E17', f'{m}_{c}', 'joules_per_correct')):.1f}"
                N[f"e17_{m}_{c}_fb"] = pct(mean(g("E17", f"{m}_{c}", "verify_fallback")))
                N[f"e17_{m}_{c}_atoms"] = f"{mean(g('E17', f'{m}_{c}', 'atoms_in_context')):.1f}"
        N["e17_peak"] = str(max(g("E17", "active_peak")))
        N["e17_maxtemp"] = f"{max(max(g('E17', f'{m}_{c}', 'max_temp_c')) for m in ('1B', '3B') for c in ('closed', 'flatRAG', 'flatRAG1', 'flatRAGverify', 'ANAatom', 'ANA', 'ANAverify')):.0f}"
        N["e18_ms"] = f"{mean(g('E18', 'update_ms_mean')):.1f}"
        for k in ("ANA_updated", "ANA_untouched", "RAG_updated", "ANA_after_rollback"):
            N[f"e18_{k}"] = pct(mean(g("E18", k, "acc")))
        for k in ("loc_precision", "loc_recall", "acc_before", "acc_after"):
            N[f"e19_{k}"] = pct(mean(g("E19", k)))
        N["e19_checked"] = f"{mean(g('E19', 'atoms_checked')):.0f}"
        N["e19_total"] = f"{mean(g('E19', 'atoms_total')):,.0f}"
        N["e19_wrong"] = f"{mean(g('E19', 'wrong_answers')):.0f}"
        N["e19_injected"] = f"{mean(g('E19', 'injected')):.0f}"
        for m in ("1B", "3B"):
            for c in ("flatRAG", "flatRAGverify", "ANAatom", "ANA", "ANAverify"):
                N[f"e20_{m}_{c}"] = pct(mean(g("E20", f"{m}_{c}", "acc")))
                N[f"e20_{m}_{c}_fb"] = pct(mean(g("E20", f"{m}_{c}", "verify_fallback")))
                N[f"e20_{m}_{c}_tok"] = f"{mean(g('E20', f'{m}_{c}', 'prompt_tokens')):.0f}"
    lo = _load("v04_lora.json")
    if lo:
        S = [v for k, v in lo.items() if k.isdigit()]
        for k in S[0]:
            if k != "seconds":
                N[f"e21_{k}"] = pct(mean(s[k] for s in S))
        N["e21_seeds"] = str(len(S))
        N["e21_gen_base"] = pct(lo["general"]["base"]); N["e21_gen_lora"] = pct(lo["general"]["lora"])
        N["e21_gen_n"] = str(lo["general"]["n"])
        tl = _load("lora_train_log.json")
        N["e21_lora_frac"] = pct(tl["lora_fraction"], 2); N["e21_lora_params"] = f"{tl['lora_params'] / 1e6:.1f}M"
        N["e21_examples"] = f"{tl['examples']:,}"; N["e21_steps"] = str(tl["steps"])
        N["e21_train_min"] = f"{tl['seconds'] / 60:.1f}"; N["e21_train_temp"] = f"{tl['max_temp_c']:.0f}"
        N["e21_rank"] = str(tl["rank"])
    if th:
        N["landauer_bit"] = f"{th['landauer_J_per_bit_300K']:.2e}"
        N["landauer_atom"] = f"{th['landauer_J_per_evicted_atom']:.1e}"
        N["sha_bound"] = f"{th['sha256_collision_bound_1e9_atoms']:.1e}"
    return N


def _dig(d, path):
    for p in path:
        d = d[p]
    return d


if __name__ == "__main__":
    for k, v in collect().items():
        print(f"{k:28s} {v}")
