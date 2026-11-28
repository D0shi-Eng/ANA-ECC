"""الرسومات الهندسية التفصيلية لمعمارية ANA-ECC (تُولَّد كملفات SVG)."""
from pathlib import Path

from svg import C, INK, LINE, MONO, MUTED, PAPER, SVG

OUT = Path(__file__).resolve().parent.parent / "figures"
OUT.mkdir(exist_ok=True)


# ---------------------------------------------------------------- F1
def fig_architecture():
    s = SVG(1040, 700)
    # حدود الحلقات الرقابية
    s.rect(14, 14, 1012, 672, C["ring"], "none", r=18, sw=1.6, dash="7 5")
    s.tag(520, 32, "SUPERVISORY RINGS  R = {atomic, core/block, filament, reasoning, execution, repair, learning}", "ring", 10)
    # المدخل
    s.box(34, 80, 150, 56, "Task X", ["natural-language / formal"], "grey")
    s.box(34, 170, 150, 66, "Encoder", ["z = Encθ(X)", "frozen or trainable"], "grey")
    s.box(34, 270, 150, 82, "Router ψ", ["p = softmax(Rψ(z))", "B* = TopK(p, k)", "validity = hard filter"], "fil")
    s.line(109, 136, 109, 168, arrow=True)
    s.line(109, 236, 109, 268, arrow=True)
    # النواة
    s.rect(240, 70, 400, 420, C["core"], C["core_bg"], r=14, sw=2)
    s.text(440, 94, "EMPTY COGNITIVE CORE  (parameters θ, workspace Sₜ)", 13, C["core"], weight="bold")
    s.rect(262, 110, 356, 64, C["core"], PAPER, r=8)
    s.text(440, 130, "Workspace Sₜ  —  starts as S₀ = {X}  (no retrieved knowledge)", 11.5, INK, weight="bold")
    s.text(440, 150, "items: task · atom packets (id, version) · intermediate results · tool outputs", 10.5, MUTED)
    s.text(440, 166, "Sₜ₊₁ = Fθ(Sₜ, Kₜ, Tₜ, Vₜ)      aₜ ~ πθ(a | Sₜ)", 10.5, INK, font=MONO)
    groups = [("UNDERSTAND", ["1 intent", "3 planning", "5 decision"]),
              ("KNOW", ["4 retrieval", "11 working memory", "12 continual learning"]),
              ("ACT", ["6 tool call", "7 skill call", "9 simulation"]),
              ("CHECK", ["2 inference", "8 verification", "10 correction"])]
    for i, (g, items) in enumerate(groups):
        x = 262 + i * 90
        s.rect(x, 188, 84, 116, C["core"], PAPER, r=6, sw=1)
        s.text(x + 42, 204, g, 10, C["core"], weight="bold")
        s.lines(x + 42, 224, items, 9.6, INK, lh=26)
    s.text(440, 322, "12 functional engines — shared modules, symbolic routines or trainable heads", 10, MUTED, italic=True)
    # حلقة الإجراء
    s.rect(262, 334, 356, 74, C["core"], PAPER, r=8)
    s.text(440, 352, "Action set A", 11, C["core"], weight="bold")
    acts = ["retrieve", "infer", "call tool", "verify", "revise plan", "ask", "abstain", "stop"]
    for i, a in enumerate(acts):
        x = 280 + (i % 4) * 86
        y = 372 + (i // 4) * 24
        s.rect(x, y - 13, 80, 19, C["core"], C["core_bg"], r=9, sw=0.8)
        s.text(x + 40, y + 1, a, 9.6)
    # المحقق
    s.rect(262, 418, 170, 58, C["ring"], C["ring_bg"], r=8)
    s.lines(347, 436, ["Verification gate", "min{vᵢ : i∈M} = 1 ∧ Σ wᵢvᵢ ≥ κ"], 10, INK)
    s.rect(448, 418, 170, 58, C["core"], PAPER, r=8)
    s.lines(533, 436, ["Sub-cores ECC₁ … ECCₘ", "shared θ, separate Sₜ"], 10, INK)
    s.line(184, 311, 238, 311, arrow=True)
    s.text(211, 302, "B*", 10, C["fil"], weight="bold")
    # المخزن
    s.rect(730, 70, 280, 420, C["store"], C["store_bg"], r=14, sw=2)
    s.text(870, 94, "ATOM STORE K  (data, not parameters)", 12.5, C["store"], weight="bold")
    blocks = [("B₁ Physics", ["mechanics", "thermo", "EM"]), ("B₂ Mathematics", ["algebra", "calculus", "stats"]),
              ("B₃ Programming", ["algorithms", "languages", "testing"]), ("B₄ Logic", ["propositional", "predicate", "fallacies"])]
    for i, (b, cores) in enumerate(blocks):
        y = 110 + i * 92
        s.rect(746, y, 248, 82, C["store"], PAPER, r=8)
        s.text(760, y + 17, b, 11, C["store"], anchor="start", weight="bold")
        for j, c in enumerate(cores):
            cx = 790 + j * 78
            s.circle(cx, y + 50, 24, C["store"], C["store_bg"], sw=1)
            for k, (dx, dy) in enumerate([(-9, -6), (6, -9), (9, 6), (-5, 9), (0, 0)]):
                col = C["bad"] if (i == 0 and j == 0 and k == 2) else C["store"]
                s.circle(cx + dx, y + 50 + dy, 3.2, col, col, sw=0.5)
            s.text(cx, y + 80, c, 8.6, MUTED)
    s.text(870, 482, "block → cores → atoms   a=(id,k,v,e,D,q,p,h)", 9.4, INK, font=MONO)
    # الشعيرات
    for i, (lab, kind) in enumerate([("knowledge", "fil"), ("result", "fil"), ("verify", "ring"), ("repair", "bad"), ("control", "grey")]):
        y = 140 + i * 62
        s.line(642, y, 728, y, C[kind], 1.6, arrow=True, marker="ah_" + kind, both=True)
        s.text(685, y - 6, lab, 9.4, C[kind], weight="bold")
    s.rect(646, 455, 80, 30, C["fil"], C["fil_bg"], r=5, sw=1)
    s.lines(686, 467, ["filaments", "carry packets"], 8.8, INK, lh=11)
    # الأدوات
    s.box(240, 512, 400, 64, "TOOLS T and SKILLS S", ["CAS (SymPy) · compiler / sandbox · simulators · search · DB",
                                                    "T* = argmax U(T | Sₜ, X)   under permissions + isolation"], "tool")
    s.line(440, 490, 440, 510, both=True, arrow=True)
    # المخرج والأثر والإصلاح
    s.box(34, 400, 170, 76, "Answer Y + trace τ", ["τ(Y) ⊆ K: atom ids", "+ versions + tools", "or ABSTAIN"], "ok")
    s.line(240, 447, 206, 447, arrow=True)
    s.box(34, 512, 170, 64, "Trace log", ["TraceID → packets", "append-only"], "grey")
    s.line(119, 476, 119, 510, arrow=True)
    s.box(730, 512, 280, 64, "REPAIR TRANSACTION", ["syndrome decode → propose → test", "commit (version+1) or rollback   Δθ = 0"], "bad")
    s.path("M204,560 C420,640 640,640 860,578", C["bad"], 1.4, arrow=True, dash="5 4", marker="ah_bad")
    s.line(870, 512, 870, 492, C["bad"], 1.4, arrow=True, marker="ah_bad")
    s.text(520, 650, "error evidence (failed checks, user reports) flows to the repair path", 10, C["bad"])
    s.text(520, 672, "legend:  purple = reasoning (trainable θ)   blue = knowledge data   green = filaments/routing   orange = supervision   red = repair", 10, MUTED)
    s.save(OUT / "f01_architecture.svg")


# ---------------------------------------------------------------- F2
def fig_dense_vs_ana():
    s = SVG(1040, 420)
    for px, title in [(20, "(a) Dense parametric model"), (530, "(b) ANA-ECC")]:
        s.rect(px, 20, 490, 380, LINE, "none", r=12)
        s.text(px + 245, 44, title, 13.5, INK, weight="bold")
    # (a)
    layers = 6
    for l in range(layers):
        x = 60 + l * 75
        for n in range(6):
            y = 80 + n * 42
            s.circle(x, y, 11, C["grey"], "url(#hatch)" if (l + n) % 2 else C["grey_bg"], sw=1)
            if l < layers - 1:
                for m in range(6):
                    s.line(x + 11, y, x + 64, 80 + m * 42, "#d3d8de", 0.5)
    for (l, n) in [(1, 2), (2, 4), (3, 1), (4, 3), (2, 0)]:
        s.circle(60 + l * 75, 80 + n * 42, 11, C["bad"], C["bad_bg"], sw=1.6)
    s.lines(265, 345, ["the fact “F = m·a” is spread over many weights W_ℓ;",
                       "an edit ΔW touches shared weights → side effects on other facts"], 11, INK)
    s.text(265, 385, "knowledge capacity ∝ parameters P", 11, C["bad"], weight="bold")
    # (b)
    s.rect(560, 80, 150, 210, C["core"], C["core_bg"], r=10, sw=1.6)
    s.lines(635, 105, ["reasoner θ", "(small)", "", "how to use", "knowledge"], 11, INK)
    s.rect(800, 70, 190, 230, C["store"], C["store_bg"], r=10, sw=1.6)
    s.text(895, 92, "atom store K", 12, C["store"], weight="bold")
    for i in range(6):
        y = 108 + i * 30
        bad = i == 2
        s.rect(815, y, 160, 22, C["bad"] if bad else C["store"], C["bad_bg"] if bad else PAPER, r=4, sw=1)
        s.text(895, y + 15, ["PHY-MEC-000001  E = ½mv²", "PHY-MEC-000002  F = m·a", "PHY-MEC-000003  p = 2mv  ✗",
                             "MAT-ALG-000417  (a+b)² …", "PRG-ALG-000088  quicksort", "LOG-PRP-000012  modus tollens"][i], 9.2, INK, font=MONO)
    for y in (130, 175, 220):
        s.line(712, y, 798, y, C["fil"], 1.5, arrow=True, both=True, marker="ah_fil")
    s.text(755, 255, "filaments", 10, C["fil"], weight="bold")
    s.path("M975,182 C1010,182 1010,236 975,236", C["ok"], 1.6, arrow=True, marker="ah_ok")
    s.text(895, 322, "replace one atom: |K′| = |K|,  Δθ = 0", 11, C["ok"], weight="bold")
    s.lines(775, 352, ["side effects limited to queries whose trace contains the atom",
                       "(Proposition 1) — the reasoner must still be shown to follow it (KEI)"], 10.5, INK)
    s.save(OUT / "f02_dense_vs_ana.svg")


# ---------------------------------------------------------------- F3
def fig_atom():
    s = SVG(1040, 470)
    s.rect(20, 20, 600, 430, C["store"], C["store_bg"], r=12, sw=1.8)
    s.text(320, 46, "Knowledge atom  a = (ID, K, V, E, D, Q, P, H)", 14, C["store"], weight="bold")
    rows = [("ID", "unique address", "PHY-MEC-000002"),
            ("K", "type + access key", "equation · newton.second_law"),
            ("V", "content", "F = m · a"),
            ("E", "embedding (frozen encoder)", "e ∈ ℝ^d  (not trained by Δθ)"),
            ("D", "dependencies / links", "→ PHY-UNIT-N, PHY-UNIT-kg, PHY-KIN-acc"),
            ("Q", "calibrated confidence", "0.997  (from verification record)"),
            ("P", "provenance + validity", "classical mechanics; constant m; v ≪ c"),
            ("H", "version history", "v3 · 2026-11-02 · commit 7f3a… · rollback→v2")]
    for i, (k, d, ex) in enumerate(rows):
        y = 66 + i * 46
        s.rect(36, y, 568, 38, C["store"], PAPER, r=6, sw=1)
        s.rect(36, y, 46, 38, C["store"], C["store"], r=6, sw=1)
        s.text(59, y + 25, k, 14, PAPER, weight="bold")
        s.text(94, y + 16, d, 10.5, MUTED, anchor="start")
        s.text(94, y + 32, ex, 11, INK, anchor="start", font=MONO)
    s.text(320, 444, "units: F [N] = m [kg] · a [m/s²]   tests: dimensional, numeric, source cross-check", 10, INK)
    s.text(830, 46, "Functional taxonomy", 14, INK, weight="bold")
    types = [("Fact", "stored value", "store"), ("Equation", "law / formula", "store"), ("Logic", "inference rule", "core"),
             ("Algorithm", "procedure + complexity", "core"), ("Concept", "abstract notion", "grey"),
             ("Relation", "typed edge", "fil"), ("Procedure", "how-to steps", "tool"), ("Constraint", "validity limits", "ring"),
             ("Experience", "verified episode", "tool"), ("Verification", "test / check", "ok")]
    for i, (t, d, k) in enumerate(types):
        x = 650 + (i % 2) * 190
        y = 66 + (i // 2) * 76
        s.rect(x, y, 176, 64, C[k], C[k + "_bg"], r=8)
        s.text(x + 88, y + 26, t + " atom", 12, C[k], weight="bold")
        s.text(x + 88, y + 46, d, 10.5, INK)
    s.text(830, 452, "shared atoms are referenced, not copied, across blocks", 10, MUTED, italic=True)
    s.save(OUT / "f03_atom.svg")


# ---------------------------------------------------------------- F4
def fig_filament():
    s = SVG(1040, 470)
    cols = [(110, "Empty Cognitive Core", "core"), (400, "Filament (channel)", "fil"),
            (690, "Knowledge Core C₁₁", "store"), (930, "Trace log", "grey")]
    for x, t, k in cols:
        s.rect(x - 90, 20, 180, 40, C[k], C[k + "_bg"], r=8)
        s.text(x, 45, t, 12, C[k], weight="bold")
        s.line(x, 60, x, 440, LINE, 1, dash="4 4")
    msgs = [(110, 400, 95, "1  REQUEST(task, key, validity ctx)", "core"),
            (400, 690, 125, "2  route by key / similarity", "fil"),
            (690, 400, 160, "3  PACKET M (see below)", "store"),
            (400, 930, 190, "4  append(TraceID, AtomID, ver)", "grey"),
            (400, 110, 222, "5  deliver M  (checksum ok)", "fil"),
            (110, 400, 258, "6  RESULT / VERIFY / REPAIR packets", "core")]
    for x1, x2, y, lab, k in msgs:
        s.line(x1, y, x2, y, C[k], 1.5, arrow=True, marker="ah_" + k)
        s.text((x1 + x2) / 2, y - 6, lab, 10.4, C[k], weight="bold")
    s.rect(130, 290, 780, 82, C["fil"], PAPER, r=8, sw=1.4)
    fields = [("TaskID", "t-91c2"), ("SourceID", "PHY-MEC"), ("AtomID", "PHY-MEC-000002"), ("Payload", "F = m·a"),
              ("Confidence", "0.997"), ("Version", "v3"), ("TraceID", "tr-55e0")]
    wsum = 0
    widths = [86, 96, 160, 118, 100, 76, 96]
    for (f, v), w in zip(fields, widths):
        x = 146 + wsum
        s.rect(x, 304, w - 6, 54, C["fil"], C["fil_bg"], r=4, sw=1)
        s.text(x + (w - 6) / 2, 324, f, 10.5, C["fil"], weight="bold")
        s.text(x + (w - 6) / 2, 345, v, 10.5, INK, font=MONO)
        wsum += w
    s.text(520, 392, "M = (TaskID, SourceID, AtomID, Payload, Confidence, Version, TraceID)", 11.5, INK, font=MONO)
    kinds = ["knowledge", "result", "execution", "verification", "correction", "feedback", "inter-core", "control & permissions"]
    for i, k in enumerate(kinds):
        x = 70 + i * 120
        s.rect(x - 56, 412, 112, 24, C["fil"], PAPER, r=12, sw=0.8)
        s.text(x, 428, k, 9.6, C["fil"])
    s.save(OUT / "f04_filament.svg")


# ---------------------------------------------------------------- F5
def fig_loop():
    s = SVG(1040, 430)
    nodes = {"S": (150, 215, "Workspace Sₜ", ["task X", "packets K≤ₜ", "tool results T≤ₜ", "checks V≤ₜ"]),
             "P": (420, 90, "Policy πθ", ["aₜ ~ πθ(a | Sₜ)"]),
             "A": (690, 215, "Act", ["retrieve → Kₜ", "tool / skill → Tₜ", "verify → Vₜ", "infer / revise"]),
             "F": (420, 340, "Update Fθ", ["Sₜ₊₁ = Fθ(Sₜ, Kₜ, Tₜ, Vₜ)"])}
    for k, (x, y, t, rows) in nodes.items():
        h = 34 + 16 * len(rows)
        s.box(x - 105, y - h / 2, 210, h, t, rows, "core", rsize=10.5, mono=k in "PF")
    s.path("M200,150 C240,95 280,90 312,90", C["core"], 1.6, arrow=True, marker="ah_core")
    s.path("M528,90 C600,90 650,120 680,148", C["core"], 1.6, arrow=True, marker="ah_core")
    s.path("M690,284 C690,330 600,340 528,340", C["core"], 1.6, arrow=True, marker="ah_core")
    s.path("M312,340 C220,340 160,320 150,282", C["core"], 1.6, arrow=True, marker="ah_core")
    s.box(860, 150, 160, 130, "Terminal", ["stop → Y + τ(Y)", "abstain → ‘unsure’", "ask → user", "budget: t ≤ T_max"], "ok")
    s.line(796, 215, 858, 215, arrow=True)
    s.box(560, 20, 220, 48, "Knowledge store K", ["via filaments, logged"], "store", rsize=10)
    s.line(690, 68, 690, 150, C["store"], 1.4, arrow=True, both=True, dash="4 3", marker="ah_store")
    s.box(20, 20, 220, 48, "S₀ = {X}", ["empty of retrieved knowledge"], "grey", rsize=10)
    s.line(130, 68, 140, 160, arrow=True, dash="4 3")
    s.text(520, 418, "θ is not changed by retrieval; only the knowledge path (atoms) or the skill path (training θ) can change behaviour", 10.5, MUTED)
    s.save(OUT / "f05_loop.svg")


# ---------------------------------------------------------------- F6
def fig_syndrome():
    s = SVG(1040, 520)
    rels = [("R1", "p = m·v"), ("R2", "W = m·g"), ("R3", "E = ½·p·v"), ("R4", "E = ½·m·v²"), ("R5", "U = m·g·h"), ("R6", "v_f² = 2·g·h")]
    atoms = ["m", "v", "p", "W", "E", "h", "U", "v_f", "g*"]
    inc = {"R1": "mvp", "R2": "mWg", "R3": "Epv", "R4": "Emv", "R5": "Umgh", "R6": "fgh"}
    amap = {"m": "m", "v": "v", "p": "p", "W": "W", "E": "E", "h": "h", "U": "U", "v_f": "f", "g*": "g"}
    s.text(260, 34, "Incidence matrix H (atoms × relation atoms)", 13.5, INK, weight="bold")
    x0, y0, cw, ch = 120, 80, 42, 38
    for j, (r, f) in enumerate(rels):
        s.text(x0 - 14, y0 + j * ch + 24, r, 11.5, INK, anchor="end", weight="bold")
        s.text(x0 - 46, y0 + j * ch + 24, f, 10, MUTED, anchor="end", font=MONO)
    for i, a in enumerate(atoms):
        s.text(x0 + i * cw + cw / 2, y0 - 10, a, 12, C["store"] if a != "g*" else C["violet"], weight="bold")
    bad_atom, failing = "m", {"R1", "R2", "R4", "R5"}
    for j, (r, _) in enumerate(rels):
        for i, a in enumerate(atoms):
            x, y = x0 + i * cw, y0 + j * ch
            on = amap[a] in inc[r]
            hl = r in failing
            s.rect(x, y, cw, ch, LINE, C["bad_bg"] if hl else PAPER, r=0, sw=0.6)
            if on:
                col = C["bad"] if (a == bad_atom) else (C["store"] if a != "g*" else C["violet"])
                s.circle(x + cw / 2, y + ch / 2, 8, col, col)
    # المتلازمة
    sx = x0 + len(atoms) * cw + 16
    s.text(sx + 22, y0 - 10, "s", 12, C["bad"], weight="bold")
    for j, (r, _) in enumerate(rels):
        v = 1 if r in failing else 0
        s.rect(sx, y0 + j * ch, 44, ch, C["bad"] if v else LINE, C["bad_bg"] if v else PAPER, r=0, sw=0.8)
        s.text(sx + 22, y0 + j * ch + 24, str(v), 13, C["bad"] if v else MUTED, weight="bold")
    s.text(x0 + 4.5 * cw, y0 + 6 * ch + 26, "column of atom m = {R1, R2, R4, R5} = syndrome s  ⇒  decode: m", 11.5, C["bad"], weight="bold")
    s.text(x0 + 4.5 * cw, y0 + 6 * ch + 46, "* g and the six equation atoms are shared by all entities: detected by failure rate across entities", 10, MUTED)
    # الخوارزمية
    bx = 640
    s.rect(bx, 60, 380, 420, C["ring"], C["ring_bg"], r=12, sw=1.6)
    s.text(bx + 190, 86, "Knowledge syndrome decoding", 13.5, C["ring"], weight="bold")
    steps = ["1  evaluate every relation instance r(e)",
             "    → residual |lhs − rhs| / |lhs| < 10⁻⁹ ?",
             "2  global step: rate(r) = #fail(r) / Nₑ",
             "    rate_r > 0.9 ⇒ shared atom; minimal cover",
             "    over {g, R1…R6} columns",
             "3  local step, each entity e:",
             "    sₑ = failed relations \\ global",
             "    find smallest set A with ∪ col(a), a∈A = s_e",
             "    |A| ≤ 2; several minima ⇒ ambiguous set",
             "4  repair transaction per candidate set:",
             "    solve a from a clean relation, apply,",
             "    re-check all r(e); commit or roll back",
             "",
             "Prop. 2: a single fault per entity is uniquely",
             "localized iff the columns of H are distinct",
             "and non-zero (as in a Hamming code)."]
    for i, t in enumerate(steps):
        s.text(bx + 18, 116 + i * 22, t, 10.6, INK if not t.startswith("Prop") and i < 13 else C["ring"],
               anchor="start", font=MONO, weight="bold" if i >= 13 else "normal")
    s.save(OUT / "f06_syndrome.svg")


# ---------------------------------------------------------------- F7
def fig_transaction():
    s = SVG(1040, 400)
    steps = [("1", "reproduce", "failure is\nobservable"), ("2", "localize", "syndrome /\nreplay on τ"),
             ("3", "intervene", "do(a ← ã),\nre-execute"), ("4", "propose", "a′ with\nprovenance"),
             ("5", "sandbox", "apply in place,\nsame address"), ("6", "test new", "failing query\npasses"),
             ("7", "test deps", "all r(e) and\nlinked atoms"), ("8", "regression", "fixed probe set\nunchanged")]
    for i, (n, t, d) in enumerate(steps):
        x = 24 + i * 126
        s.rect(x, 60, 110, 92, C["ring"], C["ring_bg"], r=8)
        s.num(x + 16, 76, n)
        s.text(x + 62, 80, t, 11.5, C["ring"], weight="bold")
        s.lines(x + 55, 108, d.split("\n"), 10, INK)
        if i < len(steps) - 1:
            s.line(x + 110, 106, x + 124, 106, arrow=True)
    s.rect(300, 210, 200, 70, C["ok"], C["ok_bg"], r=10, sw=1.6)
    s.lines(400, 236, ["9  COMMIT", "version + 1, |K′| = |K|, Δθ = 0"], 11, C["ok"], weight="bold")
    s.rect(560, 210, 200, 70, C["bad"], C["bad_bg"], r=10, sw=1.6)
    s.lines(660, 236, ["9′  ROLLBACK", "restore v, keep evidence"], 11, C["bad"], weight="bold")
    s.path("M960,152 C960,185 520,175 420,208", C["ok"], 1.5, arrow=True, marker="ah_ok")
    s.path("M980,152 C990,195 760,185 680,208", C["bad"], 1.5, arrow=True, marker="ah_bad", dash="5 4")
    s.text(560, 182, "all checks pass", 10.5, C["ok"], weight="bold")
    s.text(880, 196, "any check fails", 10.5, C["bad"], weight="bold")
    s.rect(820, 300, 200, 50, C["grey"], C["grey_bg"], r=8)
    s.lines(920, 320, ["10  evidence record", "trace, tests, diff, approver"], 10.5, INK)
    s.path("M660,280 C660,325 760,325 818,325", INK, 1.2, arrow=True, dash="3 3")
    s.path("M400,280 C400,340 700,340 818,335", INK, 1.2, arrow=True, dash="3 3")
    s.text(520, 30, "Atomic repair as an ACID-style knowledge transaction", 14, INK, weight="bold")
    s.text(420, 380, "measured in E3: 0 wrong commits over 5 × 1000 injected faults; 83.6 ± 18.8 roll-backs per run caught multi-fault mis-attributions", 10.5, MUTED)
    s.save(OUT / "f07_transaction.svg")


# ---------------------------------------------------------------- F8
def fig_rings():
    s = SVG(1040, 520)
    cx, cy = 290, 265
    rings = [(235, "learning ring — protects old knowledge, gates updates", "blue"),
             (200, "repair ring — diagnosis + transactions", "bad"),
             (165, "execution ring — tools, skills, permissions", "tool"),
             (130, "reasoning ring — inferences, intermediate results", "core"),
             (95, "filament ring — packet integrity, provenance", "fil"),
             (60, "atomic / core / block ring — atom validity", "store")]
    for r, lab, k in rings:
        col = C[k]
        s.circle(cx, cy, r, col, "none", sw=9 if r > 60 else 2, dash=None)
        s.raw(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-opacity="0.18" stroke-width="30"/>')
    s.circle(cx, cy, 40, C["core"], C["core_bg"], sw=1.6)
    s.lines(cx, cy - 4, ["ECC +", "atoms"], 11, C["core"], weight="bold")
    for i, (r, lab, k) in enumerate(rings):
        y = 60 + i * 40
        s.line(cx + r * 0.7, cy - r * 0.7, 560, y, C[k], 1, dash="2 3")
        s.text(566, y + 4, lab, 11, C[k], anchor="start", weight="bold")
    s.text(780, 320, "Diagnostic state of every component", 13, INK, weight="bold")
    states = [("ok", "green", "passed the available tests"), ("warn", "yellow", "low confidence / suspected"),
              ("bad", "red", "fault supported by test evidence"), ("blue", "blue", "learning in progress"),
              ("violet", "purple", "repair / update in progress"), ("orange", "orange", "conflict between components"),
              ("grey", "grey", "inactive or not yet evaluated")]
    for i, (k, n, d) in enumerate(states):
        y = 344 + i * 23
        s.rect(600, y - 12, 18, 16, C[k], C[k], r=3, sw=0.5)
        s.text(626, y + 1, f"{n}: {d}", 11, INK, anchor="start")
    s.text(780, 512, "eᵢ = Σⱼ wⱼ eᵢⱼ → state by calibrated thresholds; colour is a view, not knowledge", 10, MUTED)
    s.save(OUT / "f08_rings.svg")


# ---------------------------------------------------------------- F9
def fig_learning():
    s = SVG(1040, 400)
    s.box(20, 150, 150, 80, "New evidence", ["user, tool, source,", "model output"], "grey")
    s.rect(210, 120, 170, 140, C["warn"], C["warn_bg"], r=10, sw=1.6)
    s.lines(295, 145, ["QUARANTINE", "", "provenance check", "consistency with H", "sandbox replay"], 11, INK)
    s.line(170, 190, 208, 190, arrow=True)
    s.box(440, 40, 260, 120, "Path 1 · knowledge update", ["add / replace atoms", "repair transaction (Fig. 9)", "Δθ = 0, no forgetting in θ",
                                                         "for: wrong or outdated facts"], "store")
    s.box(440, 230, 260, 120, "Path 2 · skill update", ["train router / reasoner θ", "L = Σ λᵢLᵢ (incl. λ₆·L_retention)",
                                                      "counterfactual atom training", "for: wrong use of knowledge"], "core")
    s.line(380, 170, 438, 110, arrow=True)
    s.line(380, 210, 438, 280, arrow=True)
    s.box(760, 130, 260, 120, "Learning ring gate", ["retention ≥ 1 − ε on probe set", "KEI does not decay", "cost within budget",
                                                    "else reject + roll back"], "ring")
    s.line(700, 100, 758, 165, arrow=True)
    s.line(700, 290, 758, 215, arrow=True)
    s.rect(210, 300, 170, 80, C["bad"], C["bad_bg"], r=8)
    s.lines(295, 320, ["measured limit (E7):", "naive poison 0% accepted", "adaptive, consistent", "poison 100% accepted"], 10, C["bad"])
    s.line(295, 260, 295, 298, C["bad"], 1.2, dash="3 3")
    s.save(OUT / "f09_learning.svg")


# ---------------------------------------------------------------- F10
def fig_counterfactual():
    s = SVG(1040, 360)
    s.text(260, 30, "Training episode (probability ρ)", 13.5, INK, weight="bold")
    s.box(20, 50, 160, 70, "query", ["(entity e, relation r)"], "grey")
    s.box(20, 150, 160, 90, "true atom", ["a = (e, r, v)", "v = 17"], "store", mono=True)
    s.rect(220, 150, 140, 90, C["warn"], C["warn_bg"], r=8)
    s.lines(290, 175, ["swap content", "v ← ṽ ~ U(V)", "ṽ = 5"], 11, INK, font=MONO)
    s.line(180, 195, 218, 195, arrow=True)
    s.box(400, 90, 130, 110, "reasoner θ", ["emb(e) can", "memorize", "slot(ṽ) can", "be read"], "core")
    s.line(360, 195, 398, 170, arrow=True)
    s.line(180, 85, 398, 120, arrow=True)
    s.box(400, 240, 130, 60, "target", ["y = ans(ṽ) = 5"], "ok", mono=True)
    s.line(465, 238, 465, 202, C["ok"], 1.4, arrow=True, marker="ah_ok")
    s.text(270, 330, "memorizing v = 17 is never rewarded ⇒ the optimal policy reads the store", 11, C["core"], weight="bold")
    s.line(560, 20, 560, 340, LINE, 1, dash="4 4")
    s.text(800, 30, "Probe after deployment (θ frozen)", 13.5, INK, weight="bold")
    s.box(600, 60, 180, 70, "edit store only", ["v: 17 → 9", "Δθ = 0"], "store", mono=True)
    s.box(830, 60, 180, 70, "ask same query", ["prediction ŷ"], "grey")
    s.line(780, 95, 828, 95, arrow=True)
    s.box(600, 170, 180, 90, "KEI", ["ŷ = ans(new)", "= 9  ✓ follows store"], "ok", mono=True)
    s.box(830, 170, 180, 90, "Leak", ["ŷ = ans(old)", "= 17  ✗ answers", "from weights"], "bad", mono=True)
    s.line(900, 130, 700, 168, C["ok"], 1.4, arrow=True, marker="ah_ok")
    s.line(920, 130, 920, 168, C["bad"], 1.4, arrow=True, marker="ah_bad")
    s.text(800, 300, "multi-hop probe: edit the bridge atom e →r₁ e′;", 10.5, INK)
    s.text(800, 318, "retriever fetches a new evidence atom; ŷ must change", 10.5, INK)
    s.save(OUT / "f10_counterfactual.svg")


# ---------------------------------------------------------------- F11
def fig_testbed():
    s = SVG(1040, 400)
    s.text(520, 28, "ANA-ECC Prototype 0.3 — what was built and what each experiment measures", 13.5, INK, weight="bold")
    mods = [("atoms.py", "versioned atom store,\nreplace / rollback", "store"),
            ("relations.py", "6 equation atoms,\nsolver, signatures", "store"),
            ("world.py", "2,000 entities × 8 facts,\nfault injection", "grey"),
            ("engine.py", "core executor +\nreasoning ring", "core"),
            ("diagnosis.py", "syndrome decoding,\nblame baseline", "ring"),
            ("repair.py", "repair transactions", "bad"),
            ("reasoner.py", "numpy MLP reasoner,\nKEI / Leak probes", "core"),
            ("router.py", "hashed n-gram router,\nheld-out templates", "fil"),
            ("parametric.py", "linear memory,\nrank-one / null-space edit", "grey")]
    for i, (f, d, k) in enumerate(mods):
        x = 20 + (i % 9) * 113
        s.rect(x, 50, 105, 92, C[k], C[k + "_bg"], r=8)
        s.text(x + 52, 70, f, 10.5, C[k], weight="bold", font=MONO)
        s.lines(x + 52, 94, d.split("\n"), 9.4, INK)
    exps = [("E1", "routing to blocks", "router"), ("E2", "emptiness KEI / Leak", "reasoner"),
            ("E3", "1,000 injected faults", "diagnosis + repair"), ("E3b", "fault density sweep", "diagnosis"),
            ("E5", "shared-atom faults", "diagnosis"), ("E6", "ring ablation", "engine"),
            ("E7", "poisoning gate", "learning ring"), ("E8", "parametric edit collateral", "parametric"),
            ("E9", "10 continual rounds", "all"), ("E10", "scaling to 400k atoms", "diagnosis")]
    for i, (e, d, m) in enumerate(exps):
        x = 20 + (i % 5) * 203
        y = 180 + (i // 5) * 90
        s.rect(x, y, 193, 74, C["ok"], C["ok_bg"], r=8)
        s.text(x + 22, y + 24, e, 13, C["ok"], weight="bold")
        s.text(x + 44, y + 24, d, 10.5, INK, anchor="start", weight="bold")
        s.text(x + 96, y + 52, "uses: " + m, 10, MUTED)
    s.text(520, 380, "pure Python 3.13 + NumPy 2.5, CPU only, 5 seeds per configuration, ≈ 6 min total", 10.5, MUTED)
    s.save(OUT / "f11_testbed.svg")


if __name__ == "__main__":
    for fn in [fig_architecture, fig_dense_vs_ana, fig_atom, fig_filament, fig_loop, fig_syndrome,
               fig_transaction, fig_rings, fig_learning, fig_counterfactual, fig_testbed]:
        fn()
    print("figures ok")
