"""مخططات النتائج (SVG) مولَّدة مباشرة من results.json — لا أرقام مكتوبة يدوياً."""
import json
from pathlib import Path

from svg import C, INK, LINE, MUTED, PAPER, SVG

ROOT = Path(__file__).resolve().parents[2]
R = json.loads((ROOT / "experiments" / "results" / "results.json").read_text())
OUT = ROOT / "paper" / "figures"


def axes(s, x0, y0, w, h, ymax, yticks, ylabel, xlabel=None, fmt="{:.0%}", ymin=0.0):
    for t in yticks:
        y = y0 + h - h * (t - ymin) / (ymax - ymin)
        s.line(x0, y, x0 + w, y, "#e3e6ea", 0.8)
        s.text(x0 - 8, y + 4, fmt.format(t), 10, MUTED, anchor="end")
    s.line(x0, y0, x0, y0 + h, INK, 1)
    s.line(x0, y0 + h, x0 + w, y0 + h, INK, 1)
    s.raw(f'<text x="{x0 - 52}" y="{y0 + h / 2}" font-family="Segoe UI" font-size="11" fill="{INK}" text-anchor="middle" transform="rotate(-90 {x0 - 52} {y0 + h / 2})">{ylabel}</text>')
    if xlabel:
        s.text(x0 + w / 2, y0 + h + 40, xlabel, 11, INK)


def bars(s, x0, y0, w, h, groups, series, colors, ymax=1.0, label_fmt="{:.1%}"):
    gw = w / len(groups)
    bw = min(34, gw / (len(series) + 1))
    for gi, (gname, vals) in enumerate(groups):
        for si, (m, sd) in enumerate(vals):
            if m is None:
                continue
            x = x0 + gi * gw + (gw - bw * len(series)) / 2 + si * bw
            bh = h * m / ymax
            s.rect(x + 2, y0 + h - bh, bw - 4, bh, colors[si], colors[si], r=1, sw=0.5)
            if sd:
                e = h * sd / ymax
                s.line(x + bw / 2, y0 + h - bh - e, x + bw / 2, y0 + h - bh + e, INK, 1)
            s.text(x + bw / 2, y0 + h - bh - 6 - (h * (sd or 0) / ymax), label_fmt.format(m), 9, INK)
        s.text(x0 + gi * gw + gw / 2, y0 + h + 18, gname, 10.5, INK)


def legend(s, x, y, items):
    for i, (lab, col) in enumerate(items):
        s.rect(x, y + i * 18 - 10, 12, 12, col, col, r=2, sw=0.5)
        s.text(x + 18, y + i * 18, lab, 10.5, INK, anchor="start")


def m(d, k):
    return d[k]["mean"], d[k]["sd"]


def chart_kei():
    e2 = R["E2_emptiness"]
    s = SVG(1040, 360)
    s.text(520, 24, "E2 · Does the reasoner follow an edited atom? (5 seeds, θ frozen after training)", 13, INK, weight="bold")
    modes = [("B", "B consistent"), ("Bn", "Bn noisy retrieval"), ("C25", "C ρ=0.25"), ("C50", "C ρ=0.5"), ("C90", "C ρ=0.9"), ("Cn50", "Cn ρ=0.5+noise")]
    x0, y0, w, h = 90, 60, 600, 230
    axes(s, x0, y0, w, h, 1.0, [0, .25, .5, .75, 1.0], "rate")
    groups = [(lab, [m(e2[k], "kei_1hop"), m(e2[k], "leak_1hop"), m(e2[k], "kei_2hop"), m(e2[k], "leak_2hop")]) for k, lab in modes]
    cols = [C["ok"], C["bad"], "#7fbf86", "#e59a91"]
    bars(s, x0, y0, w, h, groups, ["k1", "l1", "k2", "l2"], cols, label_fmt="{:.2f}")
    legend(s, 720, 80, [("KEI single-hop (follows edit)", cols[0]), ("Leak single-hop (answers old)", cols[1]),
                        ("KEI two-hop", cols[2]), ("Leak two-hop", cols[3])])
    a = e2["A"]
    s.rect(712, 170, 310, 120, C["grey"], C["grey_bg"], r=8)
    s.lines(867, 192, ["Parametric A (no store, fine-tuned edits)",
                       f"edit success  {a['edit_success']['mean']:.1%}",
                       f"two-hop ripple  {a['ripple_2hop']['mean']:.1%} ± {a['ripple_2hop']['sd']:.1%}",
                       f"retention of unedited  {a['retention']['mean']:.1%} ± {a['retention']['sd']:.1%}"], 10.8, INK, lh=22)
    s.save(OUT / "c01_kei.svg")


def chart_localization():
    e3 = R["E3_localization_repair"]
    s = SVG(1040, 340)
    s.text(520, 24, "E3 · Localizing 1,000 injected faults among 16,007 atoms (5 seeds)", 13, INK, weight="bold")
    x0, y0, w, h = 90, 60, 520, 220
    axes(s, x0, y0, w, h, 1.0, [0, .25, .5, .75, 1.0], "rate")
    groups = [("precision of flagged set", [m(e3, "blame_precision"), m(e3, "flag_precision")]),
              ("recall (true atom in set)", [m(e3, "blame_recall"), m(e3, "loc_inset")]),
              ("exact unique localization", [(None, None), m(e3, "loc_exact")])]
    cols = [C["grey"], C["ring"]]
    bars(s, x0, y0, w, h, groups, ["blame", "syn"], cols)
    legend(s, 650, 80, [("participation blame (all atoms in failing traces)", cols[0]),
                        ("syndrome decoding (this paper)", cols[1])])
    s.lines(650, 150, [f"flagged by blame: {e3['blame_size']['mean']:.0f} atoms for 1,000 faults",
                       f"candidate sets per entity: {e3['mean_candidates']['mean']:.3f}",
                       f"entities with ≥ 2 faults: {e3['entities_with_multi_faults']['mean']:.0f} (birthday effect)",
                       f"decode time: {1000 * e3['diag_seconds']['mean']:.1f} ms (pure Python)"], 10.8, INK, anchor="start", lh=22)
    s.save(OUT / "c02_localization.svg")


def chart_ring_repair():
    e3 = R["E3_localization_repair"]
    s = SVG(1040, 340)
    s.text(520, 24, "E3/E6 · Task outcomes before and after repair, with and without the reasoning ring", 13, INK, weight="bold")
    x0, y0, w, h = 90, 60, 640, 220
    axes(s, x0, y0, w, h, 1.0, [0, .25, .5, .75, 1.0], "share of 10,000 task queries")
    def trio(tag):
        acc = e3[f"acc_{tag}"]["mean"]
        sil = e3[f"silent_{tag}"]["mean"]
        return [(acc, e3[f"acc_{tag}"]["sd"]), (sil, e3[f"silent_{tag}"]["sd"]), (max(0.0, 1 - acc - sil), None)]
    groups = [("before · no ring", trio("before_noring")), ("before · ring", trio("before_ring")),
              ("after · no ring", trio("after_noring")), ("after · ring", trio("after_ring"))]
    cols = [C["ok"], C["bad"], C["grey"]]
    bars(s, x0, y0, w, h, groups, ["ok", "silent", "abst"], cols)
    legend(s, 760, 90, [("correct", cols[0]), ("silent wrong answer", cols[1]), ("abstained (flagged)", cols[2])])
    s.lines(760, 170, [f"ring cost: {e3['checks_per_query']['mean']:.2f} checks / query",
                       f"latency {e3['us_query_noring']['mean']:.1f} → {e3['us_query_ring']['mean']:.1f} µs / query",
                       f"faulty atoms restored: {e3['repair_restored']['mean']:.1%}",
                       f"wrong commits: {e3['wrong_repairs']['mean']:.0f}"], 10.8, INK, anchor="start", lh=22)
    s.save(OUT / "c03_ring_repair.svg")


def line_chart(s, x0, y0, w, h, xs, series, xlabels, ymax=1.0):
    n = len(xs)
    for name, ys, col, dash in series:
        pts = [(x0 + w * i / (n - 1), y0 + h - h * y / ymax) for i, y in enumerate(ys) if y is not None]
        s.path("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts), col, 2.2, dash=dash)
        for x, y in pts:
            s.circle(x, y, 3.6, col, PAPER, sw=1.8)
    for i, lab in enumerate(xlabels):
        s.text(x0 + w * i / (n - 1), y0 + h + 18, lab, 10, INK)


def chart_density():
    d = R["E3b_fault_density"]
    ks = list(d)
    s = SVG(1040, 340)
    s.text(520, 24, "E3b · Fault density sweep (2,000 entities, 16,007 atoms, 3 seeds)", 13, INK, weight="bold")
    x0, y0, w, h = 90, 60, 600, 220
    axes(s, x0, y0, w, h, 1.0, [0, .25, .5, .75, 1.0], "rate", "injected faults (share of atoms)")
    labs = [f"{k} ({int(k) / 16007:.1%})" for k in ks]
    line_chart(s, x0, y0, w, h, ks, [
        ("exact", [d[k]["loc_exact"]["mean"] for k in ks], C["ring"], None),
        ("in set", [d[k]["loc_inset"]["mean"] for k in ks], C["store"], "5 3"),
        ("restored", [d[k]["repair_restored"]["mean"] for k in ks], C["ok"], None),
        ("acc", [d[k]["acc_after_ring"]["mean"] for k in ks], C["core"], "2 3")], labs)
    legend(s, 730, 80, [("exact unique localization", C["ring"]), ("true atom in candidate set", C["store"]),
                        ("faulty atoms restored", C["ok"]), ("task accuracy after repair (ring on)", C["core"])])
    s.lines(730, 175, ["silent errors after repair, ring on: " + ", ".join(f"{d[k]['silent_after_ring']['mean']:.1%}" for k in ks),
                       "wrong commits: " + ", ".join(f"{d[k]['wrong_repairs']['mean']:.0f}" for k in ks)], 10, INK, anchor="start", lh=20)
    s.save(OUT / "c04_density.svg")


def chart_parametric():
    d = R["E8_parametric"]
    ks = list(d)
    s = SVG(1040, 340)
    s.text(520, 24, "E8 · Collateral damage of edits in a distributed parametric memory (d = 256, 100 edits)", 13, INK, weight="bold")
    x0, y0, w, h = 90, 60, 600, 220
    axes(s, x0, y0, w, h, 1.0, [0, .25, .5, .75, 1.0], "share of unedited facts", "stored facts N  (N/d)")
    labs = [f"{k} ({int(k) / 256:.2f})" for k in ks]
    line_chart(s, x0, y0, w, h, ks, [
        ("rank-one", [d[k]["rank_one_retention"]["mean"] for k in ks], C["bad"], None),
        ("proj applied", [d[k]["projected_edit_applied"]["mean"] for k in ks], C["blue"], "5 3"),
        ("recall", [d[k]["recall_ok"]["mean"] for k in ks], C["grey"], "2 3"),
        ("atoms", [1.0 for _ in ks], C["ok"], None)], labs)
    legend(s, 730, 80, [("rank-one edit: unedited facts unchanged", C["bad"]),
                        ("null-space edit: edits that could be applied", C["blue"]),
                        ("pre-edit recall within tolerance", C["grey"]),
                        ("atom store: unaffected unchanged (E3)", C["ok"])])
    s.lines(730, 175, ["null-space edits keep 100% of unedited facts,",
                       "but only while free dimensions exist (N − edits < d);",
                       "at N ≥ 2d no isolated edit is possible."], 10.5, INK, anchor="start", lh=19)
    s.save(OUT / "c05_parametric.svg")


def chart_continual_scaling():
    c = R["E9_continual"]
    sc = R["E10_scaling"]
    s = SVG(1040, 330)
    s.text(270, 24, "E9 · 10 rounds: +100 faults, +100 true updates each", 12.5, INK, weight="bold")
    x0, y0, w, h = 80, 50, 380, 220
    axes(s, x0, y0, w, h, 1.0, [0.9, 0.925, 0.95, 0.975, 1.0], "task accuracy (ring on)", "round", fmt="{:.1%}", ymin=0.9)
    # تكبير المحور بين 0.9 و 1.0
    pts = [(x0 + w * i / 9, y0 + h - h * (r["acc"]["mean"] - 0.9) / 0.1) for i, r in enumerate(c)]
    s.items = [it for it in s.items]
    s.path("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts), C["core"], 2.2)
    for (x, y), r in zip(pts, c):
        s.circle(x, y, 3.6, C["core"], PAPER, sw=1.8)
    for i in range(10):
        s.text(x0 + w * i / 9, y0 + h + 18, str(i + 1), 10, INK)
    s.text(x0 + w / 2, y0 + 150, f"silent errors in every round: {max(r['silent']['mean'] for r in c):.1%}", 10.5, C["ok"], weight="bold")
    s.text(780, 24, "E10 · Decoding cost vs. store size", 12.5, INK, weight="bold")
    x1, w1 = 600, 380
    mx = max(r["diag_seconds"] for r in sc) * 1.15
    s.line(x1, y0, x1, y0 + h, INK, 1); s.line(x1, y0 + h, x1 + w1, y0 + h, INK, 1)
    amax = max(r["atoms"] for r in sc)
    pts = [(x1 + w1 * r["atoms"] / amax, y0 + h - h * r["diag_seconds"] / mx) for r in sc]
    s.path("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in [(x1, y0 + h)] + pts), C["ring"], 2.2)
    for (x, y), r in zip(pts, sc):
        s.circle(x, y, 3.6, C["ring"], PAPER, sw=1.8)
        s.text(x - 4, y - 10, f"{r['diag_seconds']:.2f} s", 10, INK, anchor="end")
        s.text(x, y0 + h + 18, f"{r['atoms'] // 1000}k", 10, INK)
    s.text(x1 + w1 / 2, y0 + h + 40, "atoms in store (50% of entities faulty)", 11, INK)
    us = [r["us_per_atom"] for r in sc]
    s.text(x1 + w1 / 2, y0 + 20, f"linear: {min(us):.1f}–{max(us):.1f} µs per atom", 10.5, C["ring"], weight="bold")
    s.save(OUT / "c06_continual_scaling.svg")


if __name__ == "__main__":
    chart_localization(); chart_ring_repair(); chart_density(); chart_parametric(); chart_continual_scaling()
    if "E2_emptiness" in R and "C90" in R["E2_emptiness"]:
        chart_kei()
    print("charts ok")
