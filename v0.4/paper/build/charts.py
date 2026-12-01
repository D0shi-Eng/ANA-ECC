"""مخططات نتائج v0.4 (SVG) مولَّدة مباشرة من v04_cpu.json وv04_llm.json — لا أرقام يدوية."""
import json
import statistics as st
from pathlib import Path

from svg import C, INK, MUTED, SVG

ROOT = Path(__file__).resolve().parents[2]
CPU = json.loads((ROOT / "results" / "v04_cpu.json").read_text(encoding="utf-8"))
LLM_P = ROOT / "results" / "v04_llm.json"
LLM = json.loads(LLM_P.read_text(encoding="utf-8")) if LLM_P.exists() else {}
OUT = ROOT / "paper" / "figures"


def mean_sd(xs):
    xs = list(xs)
    return st.fmean(xs), (st.stdev(xs) if len(xs) > 1 else 0.0)


def axes(s, x0, y0, w, h, ymax, yticks, ylabel, fmt="{:.0%}", ymin=0.0, xlabel=None):
    for t in yticks:
        y = y0 + h - h * (t - ymin) / (ymax - ymin)
        s.line(x0, y, x0 + w, y, "#e3e6ea", 0.8)
        s.text(x0 - 8, y + 4, fmt.format(t), 10, MUTED, anchor="end")
    s.line(x0, y0, x0, y0 + h, INK, 1)
    s.line(x0, y0 + h, x0 + w, y0 + h, INK, 1)
    s.raw(f'<text x="{x0 - 55}" y="{y0 + h / 2}" font-family="Segoe UI" font-size="11" fill="{INK}" '
          f'text-anchor="middle" transform="rotate(-90 {x0 - 55} {y0 + h / 2})">{ylabel}</text>')
    if xlabel:
        s.text(x0 + w / 2, y0 + h + 38, xlabel, 11, INK)


def bars(s, x0, y0, w, h, groups, colors, ymax=1.0, fmt="{:.1%}"):
    gw = w / len(groups)
    n = max(len(v) for _, v in groups)
    bw = min(38, gw / (n + 1))
    for gi, (gname, vals) in enumerate(groups):
        for si, (m, sd) in enumerate(vals):
            if m is None:
                continue
            x = x0 + gi * gw + (gw - bw * len(vals)) / 2 + si * bw
            bh = h * m / ymax
            s.rect(x + 2, y0 + h - bh, bw - 4, bh, colors[si], colors[si], r=1, sw=0.5)
            if sd:
                e = h * sd / ymax
                s.line(x + bw / 2, y0 + h - bh - e, x + bw / 2, y0 + h - bh + e, INK, 1)
            s.text(x + bw / 2, y0 + h - bh - 6 - h * (sd or 0) / ymax, fmt.format(m), 9, INK)
        s.text(x0 + gi * gw + gw / 2, y0 + h + 18, gname, 10.5, INK)


def legend(s, x, y, items):
    for i, (lab, col) in enumerate(items):
        s.rect(x, y + i * 18 - 10, 12, 12, col, col, r=2, sw=0.5)
        s.text(x + 18, y + i * 18, lab, 10.5, INK, anchor="start")


# ------------------------------------------------------------------ E12
def chart_budget():
    rows = CPU["E12"]["per_seed"]
    ns = [c["n"] for c in rows[0]["curve"]]
    s = SVG(1100, 380)
    s.text(550, 24, "E12 · Active memory stays at K_max while dormant knowledge grows to 100,000 atoms (5 seeds)", 13, INK, weight="bold")
    x0, y0, w, h = 100, 60, 430, 250
    kmax = 64
    peak = [mean_sd(r["curve"][i]["active_peak"] for r in rows)[0] for i in range(len(ns))]
    kb = [mean_sd(r["curve"][i]["dormant_bytes"] / 1e6 for r in rows)[0] for i in range(len(ns))]
    ymax = max(kb) * 1.1
    axes(s, x0, y0, w, h, ymax, [ymax * t / 4 for t in range(5)], "dormant A⁻ (MB)", fmt="{:.0f}",
         xlabel="atoms acquired N (log scale)")
    import math
    lx = lambda n: x0 + w * (math.log10(n) - 3) / 2   # noqa: E731
    pts = " ".join(f"{lx(n):.1f},{y0 + h - h * v / ymax:.1f}" for n, v in zip(ns, kb))
    s.raw(f'<polyline points="{pts}" fill="none" stroke="{C["store"]}" stroke-width="2.2"/>')
    for n, v, p in zip(ns, kb, peak):
        s.circle(lx(n), y0 + h - h * v / ymax, 4, C["store"], C["store"])
        s.text(lx(n), y0 + h - h * v / ymax - 10, f"{v:.1f} MB", 9.5, C["store"])
        s.text(lx(n), y0 + h + 18, f"{n:,}", 10, INK)
        s.text(lx(n), y0 + 16, f"peak {p:.0f}", 9.5, C["core"], weight="bold")
    s.line(x0, y0 + 24, x0 + w, y0 + 24, C["core"], 1.5, dash="5 3")
    s.text(x0 + w - 4, y0 + 36, f"active slots = K_max = {kmax}", 10, C["core"], anchor="end")
    # زمن الاسترجاع مقابل N
    x1 = 640
    rec = [mean_sd(r["curve"][i]["recall_us"] for r in rows) for i in range(len(ns))]
    ymx = max(m + sd for m, sd in rec) * 1.3
    axes(s, x1, y0, 160, h, ymx, [ymx * t / 4 for t in range(5)], "recall latency (µs)", fmt="{:.0f}")
    bars(s, x1, y0, 160, h, [(f"{n // 1000}k", [rec[i]]) for i, n in enumerate(ns)], [C["fil"]], ymax=ymx, fmt="{:.0f}")
    z = rows[0]["zipf_hit_rate"]
    zk = sorted(z, key=int)
    x2 = 900
    zm = [mean_sd(r["zipf_hit_rate"][k] for r in rows) for k in zk]
    axes(s, x2, y0, 170, h, 1.0, [0, .25, .5, .75, 1], "A⁰ hit rate (Zipf s=1)")
    bars(s, x2, y0, 170, h, [(k, [zm[i]]) for i, k in enumerate(zk)], [C["violet"]], fmt="{:.0%}")
    s.text(985, y0 + h + 38, "K_max", 11, INK)
    s.save(OUT / "c01_budget.svg")


# ------------------------------------------------------------------ E13
def chart_kdna():
    rows = CPU["E13"]["per_seed"]
    s = SVG(1100, 340)
    s.text(550, 24, "E13 · K-DNA is lossless, compresses, and never returns corrupted knowledge (5 seeds × 20,000 atoms)", 13, INK, weight="bold")
    x0, y0, w, h = 100, 60, 380, 220
    vals = [mean_sd(r[k] for r in rows) for k in ("raw_bytes_per_atom", "kdna_bytes_per_atom", "kdna_dict_bytes_per_atom")]
    ymax = vals[0][0] * 1.25
    axes(s, x0, y0, w, h, ymax, [0, 50, 100, 150, 200, 250], "bytes per atom", fmt="{:.0f}")
    bars(s, x0, y0, w, h, [("canonical raw", [vals[0]]), ("K-DNA deflate", [vals[1]]), ("K-DNA + block dict", [vals[2]])],
         [C["store"]], ymax=ymax, fmt="{:.0f}")
    ll = mean_sd(r["lossless_dict"] for r in rows)[0]
    det = mean_sd(r["bitflip_detection"] for r in rows)
    ben = mean_sd(r["bitflip_benign"] for r in rows)
    silent = sum(r["bitflip_silent_corruption"] for r in rows)
    s.rect(540, 60, 260, 220, C["ok"], C["ok_bg"], r=8)
    s.lines(670, 88, ["Decode(Encode(K)) = K", f"{ll:.2%} of 100,000", "", "single bit flips (25,000)",
                      f"detected  {det[0]:.2%}", f"benign (padding)  {ben[0]:.2%}", f"silent corruption  {silent}"],
            11.5, INK, lh=24)
    r0 = rows[0]
    x3 = 860
    N = [10, 100, 300]
    ymax = max(r0["derived_bytes"].values()) * 1.15
    import math
    s.text(970, 60, "rule atom vs derived facts", 11, INK, weight="bold")
    for i, n in enumerate(N):
        y = 90 + i * 60
        v = r0["derived_bytes"][str(n)]
        s.text(x3, y, f"{n}×{n} products", 10.5, INK, anchor="start")
        bw = 150 * math.log10(v) / math.log10(ymax)
        s.rect(x3, y + 6, bw, 16, C["bad"], C["bad"], r=1)
        s.text(x3 + bw + 4, y + 19, f"{v / 1e3:,.0f} kB", 9.5, INK, anchor="start")
    s.rect(x3, 276 - 22, 150 * math.log10(r0["rule_bytes"]) / math.log10(ymax), 16, C["ok"], C["ok"], r=1)
    s.text(x3, 248, "one executable rule atom", 10.5, INK, anchor="start")
    s.text(x3 + 120, 266, f"{r0['rule_bytes']} B", 9.5, INK, anchor="start")
    s.save(OUT / "c02_kdna.svg")


# ------------------------------------------------------------------ E14 + E16
def chart_dedup_routing():
    rows = CPU["E14"]["per_seed"]
    s = SVG(1100, 390)
    s.text(550, 24, "E14 · Anti-duplication (AADC) vs. baselines      E16 · Hierarchical vs. flat routing (5 seeds)", 13, INK, weight="bold")
    x0, y0, w, h = 90, 60, 520, 230
    axes(s, x0, y0, w, h, 1.0, [0, .25, .5, .75, 1], "rate")
    pol = [("exact", "exact string"), ("key_only", "subject+relation"), ("aadc", "AADC (semantic key)")]
    mets = [("precision", "merge precision"), ("surface_recall", "surface-dup recall"),
            ("conflicts_flagged", "conflicts flagged"), ("condition_kept_distinct", "conditions kept"),
            ("synonym_recall", "synonym recall")]
    cols = [C["grey"], C["orange"], C["ok"]]
    groups = [(lab, [mean_sd(r[p][m] for r in rows) for p, _ in pol]) for m, lab in mets]
    bars(s, x0, y0, w, h, groups, cols, fmt="{:.0%}")
    legend(s, 100, 372, [(f"{lab}  (false merges: {mean_sd(r[p]['false_merges'] for r in rows)[0]:.0f})", c)
                         for (p, lab), c in zip(pol, cols)][:1])
    legend(s, 360, 372, [(f"{pol[1][1]} (false merges {mean_sd(r['key_only']['false_merges'] for r in rows)[0]:.0f})", cols[1])])
    legend(s, 650, 372, [(f"{pol[2][1]} (false merges {mean_sd(r['aadc']['false_merges'] for r in rows)[0]:.0f})", cols[2])])
    r16 = CPU["E16"]["per_seed"]
    x1 = 760
    names = [("flat", "flat"), ("hier_beam1", "hier w=1"), ("hier_beam2", "hier w=2")]
    acc = [mean_sd(r[k]["acc"] for r in r16) for k, _ in names]
    cmp_ = [mean_sd(r[k]["comparisons"] for r in r16)[0] for k, _ in names]
    axes(s, x1, y0, 300, h, 1.0, [0, .25, .5, .75, 1], "top-1 stem accuracy")
    bars(s, x1, y0, 300, h, [(f"{lab}", [a]) for (_, lab), a in zip(names, acc)], [C["fil"]], fmt="{:.1%}")
    for i, c in enumerate(cmp_):
        s.text(x1 + 50 + i * 100, y0 + h + 36, f"{c:.0f} comparisons", 10, C["violet"])
    s.save(OUT / "c03_dedup_routing.svg")


# ------------------------------------------------------------------ E17–E20
def _llm(path):
    out = []
    for sd in LLM.values():
        d = sd
        for p in path:
            d = d[p]
        out.append(d)
    return mean_sd(out)


def chart_llm():
    if not LLM:
        return
    s = SVG(1100, 400)
    s.text(550, 24, f"E17 · Frozen Llama-3.2 on unseen knowledge ({len(LLM)} seeds × 300 questions, Δθ = 0)", 13, INK, weight="bold")
    x0, y0, w, h = 90, 60, 560, 240
    axes(s, x0, y0, w, h, 1.0, [0, .25, .5, .75, 1], "exact-value accuracy")
    conds = [("closed", "closed book"), ("flatRAG1", "RAG k=1"), ("flatRAG", "RAG k=7"), ("flatRAGverify", "RAG k=7 + verify"),
             ("ANAatom", "ANA 1 atom"), ("ANA", "ANA entity"), ("ANAverify", "ANA + verify cell")]
    cols = [C["grey"], "#e9b37a", C["orange"], "#a0522d", "#b7dcb9", "#5fae67", C["ok"]]
    groups = [(m, [_llm(["E17", f"{m}_{c}", "acc"]) for c, _ in conds]) for m in ("1B", "3B")]
    bars(s, x0, y0, w, h, groups, cols, fmt="{:.1%}")
    for i, ((_, lab), c) in enumerate(zip(conds, cols)):
        legend(s, 70 + (i % 4) * 150, 344 + (i // 4) * 18, [(lab, c)])
    x1 = 760
    tok = [_llm(["E17", f"1B_{c}", "prompt_tokens"]) for c, _ in conds]
    jpc = [_llm(["E17", f"1B_{c}", "joules_per_correct"]) for c, _ in conds]
    ymx = max(m for m, _ in tok) * 1.3
    axes(s, x1, y0, 300, h, ymx, [ymx * t / 4 for t in range(5)], "1B prompt tokens / question", fmt="{:.0f}")
    short = ["closed", "R1", "R7", "R7v", "A1", "A", "Av"]
    bars(s, x1, y0, 300, h, [(short[i], [t]) for i, t in enumerate(tok)], [C["violet"]], ymax=ymx, fmt="{:.0f}")
    for i, (m, _) in enumerate(jpc):
        s.text(x1 + 21 + i * 43, y0 + h + 34, "—" if i == 0 else f"{m:.0f}", 9.5, C["bad"])
    s.text(x1 + 150, y0 + h + 50, "GPU joules per correct answer (1B)", 9.5, C["bad"])
    s.save(OUT / "c04_llm_acquisition.svg")

    s = SVG(1100, 380)
    s.text(550, 24, "E18 · update & rollback without training    E19 · localization via τ    E20 · two-hop through atom links", 13, INK, weight="bold")
    x0, y0, w, h = 90, 60, 420, 230
    axes(s, x0, y0, w, h, 1.0, [0, .25, .5, .75, 1], "accuracy (1B)")
    g = [("updated facts", [_llm(["E18", "ANA_updated", "acc"]), _llm(["E18", "RAG_updated", "acc"])]),
         ("untouched facts", [_llm(["E18", "ANA_untouched", "acc"]), (None, None)]),
         ("after rollback", [_llm(["E18", "ANA_after_rollback", "acc"]), (None, None)])]
    bars(s, x0, y0, w, h, g, [C["ok"], C["orange"]], fmt="{:.1%}")
    um = _llm(["E18", "update_ms_mean"])[0]
    s.text(x0 + w / 2, y0 + h + 40, f"mean update cost {um:.1f} ms per fact on CPU, Δθ = 0", 10.5, C["ring"])
    x1 = 590
    axes(s, x1, y0, 200, h, 1.0, [0, .25, .5, .75, 1], "")
    bars(s, x1, y0, 200, h, [("before", [_llm(["E19", "acc_before"])]), ("after fix", [_llm(["E19", "acc_after"])])],
         [C["fil"]], fmt="{:.1%}")
    lp, lr = _llm(["E19", "loc_precision"])[0], _llm(["E19", "loc_recall"])[0]
    ck, tot = _llm(["E19", "atoms_checked"])[0], _llm(["E19", "atoms_total"])[0]
    s.lines(x1 + 100, y0 + h + 34, [f"loc. P {lp:.0%} · R {lr:.0%}", f"{ck:.0f} of {tot:.0f} atoms checked"], 10, C["bad"], lh=15)
    x2 = 860
    axes(s, x2, y0, 200, h, 1.0, [0, .25, .5, .75, 1], "")
    bars(s, x2, y0, 200, h, [(m, [_llm(["E20", f"{m}_{c}", "acc"]) for c in ("flatRAG", "flatRAGverify", "ANA", "ANAverify")]) for m in ("1B", "3B")],
         [C["orange"], "#a0522d", "#5fae67", C["ok"]], fmt="{:.0%}")
    legend(s, 560, 360, [("RAG k=7", C["orange"])])
    legend(s, 650, 360, [("RAG+verify", "#a0522d")])
    legend(s, 760, 360, [("ANA entity", "#5fae67")])
    legend(s, 870, 360, [("ANA + verify cell", C["ok"])])
    s.save(OUT / "c05_llm_update_loc_hops.svg")


LORA_P = ROOT / "results" / "v04_lora.json"


def chart_lora():
    if not LORA_P.exists():
        return
    lo = json.loads(LORA_P.read_text(encoding="utf-8"))
    S = [v for k, v in lo.items() if k.isdigit()]
    g = lambda k: mean_sd(x[k] for x in S)   # noqa: E731
    s = SVG(1100, 380)
    s.text(550, 24, f"E21 · Atom-trained 1B reader (LoRA, {len(S)} seeds, no verification cell): base vs trained, same questions", 13, INK, weight="bold")
    x0, y0, w, h = 90, 60, 800, 230
    axes(s, x0, y0, w, h, 1.0, [0, .25, .5, .75, 1], "accuracy (1B)")
    conds = [("flatRAG1", "RAG k=1"), ("flatRAG", "RAG k=7"), ("ANAatom", "ANA 1 atom"), ("ANA", "ANA entity"),
             ("hop_flatRAG", "2-hop RAG"), ("hop_ANA", "2-hop ANA"), ("updated", "edited facts (ANA)")]
    bars(s, x0, y0, w, h, [(lab, [g(f"base_{c}"), g(f"lora_{c}")]) for c, lab in conds], [C["grey"], C["ok"]], fmt="{:.0%}")
    legend(s, 300, 352, [("base Llama-3.2-1B-Instruct", C["grey"])])
    legend(s, 560, 352, [("+ atom-reader LoRA", C["ok"])])
    gb, gl = lo["general"]["base"], lo["general"]["lora"]
    s.rect(920, 80, 160, 150, C["ring"], C["ring_bg"], r=8)
    s.lines(1000, 104, ["general knowledge", f"({lo['general']['n']} real questions,", "no atoms)", "",
                        f"base {gb:.1%}", f"LoRA {gl:.1%}"], 11, INK, lh=19)
    s.save(OUT / "c06_lora.svg")


if __name__ == "__main__":
    chart_lora()
    chart_kdna(); chart_dedup_routing()
    if "E12" in CPU:
        chart_budget()
    chart_llm()
    print("charts ok")
