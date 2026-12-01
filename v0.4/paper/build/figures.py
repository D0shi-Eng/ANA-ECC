"""الرسومات الهندسية لـ ANA-ECC v0.4 (الذاكرة الذرية ثنائية الحالة) — SVG بلا مكتبات خارجية."""
import math
from pathlib import Path

from svg import C, INK, LINE, MONO, MUTED, PAPER, SVG

OUT = Path(__file__).resolve().parent.parent / "figures"
OUT.mkdir(exist_ok=True)


def atom(s, x, y, r, kind, label=None, state=None):
    """ذرة مرسومة: نواة + مدار؛ الحالة تحدد النمط (A⁺ ممتلئة، A⁻ مظللة، A⁰ مجوفة)."""
    col = C[kind]
    if state == "neg":
        s.circle(x, y, r, col, "url(#hatch)", sw=1.3)
    elif state == "empty":
        s.circle(x, y, r, col, PAPER, sw=1.3, dash="3 2")
    else:
        s.circle(x, y, r, col, C[kind + "_bg"], sw=1.3)
        s.circle(x, y, r * 0.32, col, col, sw=0.8)
    s.raw(f'<ellipse cx="{x}" cy="{y}" rx="{r * 1.35}" ry="{r * 0.45}" fill="none" stroke="{col}" '
          f'stroke-width="0.7" opacity="0.6" transform="rotate(-25 {x} {y})"/>')
    if label:
        s.text(x, y + r + 13, label, 9.5, col, font=MONO)


def capillary(s, x1, y1, x2, y2, bend=40, kind="fil", sw=1.6, arrow=True, dash=None):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy) or 1
    cx, cy = mx - dy / L * bend, my + dx / L * bend
    s.path(f"M{x1},{y1} Q{cx},{cy} {x2},{y2}", C[kind], sw, arrow=arrow, marker="ah_" + kind, dash=dash)


def hexagon(s, cx, cy, r, kind, title=None, sw=1.5):
    pts = " ".join(f"{cx + r * math.cos(math.radians(60 * i + 30)):.1f},{cy + r * math.sin(math.radians(60 * i + 30)):.1f}"
                   for i in range(6))
    s.raw(f'<polygon points="{pts}" fill="{C[kind + "_bg"]}" stroke="{C[kind]}" stroke-width="{sw}"/>')
    if title:
        s.text(cx, cy - r + 22, title, 11, C[kind], weight="bold")


# ------------------------------------------------------------------ G1
def fig_overview():
    s = SVG(1100, 640)
    s.text(550, 28, "ANA-ECC v0.4 — knowledge hierarchy, bipolar atomic memory and capillaries", 15, INK, weight="bold")
    # البلوكات كسداسيات، داخلها خلايا وخلايا جذعية وذرات
    blocks = [(170, 200, "B01 mathematics"), (170, 450, "B02 physics")]
    for bx, by, name in blocks:
        hexagon(s, bx, by, 125, "store", name)
        for j, (cx, cy) in enumerate(((bx - 45, by - 10), (bx + 45, by + 35))):
            s.circle(cx, cy, 42, C["store"], PAPER, sw=1.2)
            s.text(cx, cy - 28, f"C0{j + 1}", 9.5, C["store"], weight="bold")
            for k, (sx, sy) in enumerate(((cx - 15, cy + 2), (cx + 16, cy + 6))):
                s.circle(sx, sy, 13, C["violet"], PAPER, sw=1, dash="2 2")
                atom(s, sx, sy, 5, "store", state="neg")
    s.text(170, 600, "block ⊃ cell ⊃ stem cell ⊃ dormant atoms A⁻", 10.5, MUTED, italic=True)
    # المقطع الخامل على القرص
    s.rect(330, 90, 170, 470, C["store"], C["store_bg"], r=10)
    s.text(415, 112, "A⁻ dormant segment", 11.5, C["store"], weight="bold")
    s.text(415, 128, "append-only K-DNA", 9.5, MUTED)
    for i in range(14):
        y = 142 + i * 28
        s.rect(345, y, 140, 22, C["store"], "url(#hatch)" if i % 3 else PAPER, r=3, sw=0.8)
        s.text(415, y + 15, f"B0{1 + i % 2}.C0{1 + i % 3}.S0{1 + i % 2}.A{i + 1:06d}", 8.8, INK, font=MONO)
    # الفهرس KDAC
    s.rect(545, 90, 190, 150, C["ring"], C["ring_bg"], r=10)
    s.text(640, 112, "KDAC address index", 11.5, C["ring"], weight="bold")
    s.lines(640, 134, ["addr → (offset, len)", "SHA-256 fingerprint", "version · status", "semantic key (AADC)",
                       "green ● / red ●"], 10, INK, font=MONO, lh=18)
    # سجل WAL
    s.rect(545, 262, 190, 92, C["grey"], C["grey_bg"], r=10)
    s.text(640, 284, "write-ahead journal", 11.5, C["grey"], weight="bold")
    s.lines(640, 304, ["BEGIN(K) → COMMIT", "redo on restart"], 10, INK, font=MONO, lh=18)
    # المساحة النشطة: فتحات A⁺/A⁰
    s.rect(545, 380, 190, 180, C["core"], C["core_bg"], r=10)
    s.text(640, 402, "active pool  |A| ≤ K_max", 11.5, C["core"], weight="bold")
    states = ["pos", "empty", "rec", "empty", "pos", "rec", "empty", "empty", "rec", "empty", "empty", "pos"]
    for i, st in enumerate(states):
        x, y = 575 + (i % 4) * 43, 432 + (i // 4) * 42
        atom(s, x, y, 11, "core" if st != "rec" else "fil", state={"pos": None, "empty": "empty", "rec": None}[st])
    s.text(640, 553, "A⁺ learning · A⁰ empty · A⁰* recalled copy", 9.2, MUTED)
    # الخلية الفارغة
    hexagon(s, 920, 330, 150, "core", "Empty Computational Cell (DCW)")
    s.lines(920, 268, ["S₀ = {X}  (no stored knowledge)", "frozen reasoner θ  (Δθ = 0)", "route → address → recall",
                       "follow atom relations", "answer Y with trace τ", "release A⁰ after task"], 10.5, INK, lh=19)
    s.rect(850, 420, 140, 40, C["ok"], C["ok_bg"], r=6)
    s.text(920, 445, "τ = {(addr, ver)}", 10.5, C["ok"], font=MONO, weight="bold")
    # الشعيرات
    capillary(s, 296, 200, 343, 170, 18)
    capillary(s, 296, 450, 343, 470, -18)
    capillary(s, 485, 160, 548, 150, -20)
    capillary(s, 500, 500, 548, 480, 20, dash="5 3")
    capillary(s, 735, 470, 790, 400, 30)
    capillary(s, 790, 260, 735, 170, 30)
    capillary(s, 640, 240, 640, 262, 0, kind="grey")
    s.text(760, 470, "recall", 9.5, C["fil"], italic=True)
    s.text(530, 545, "migrate", 9.5, C["fil"], italic=True)
    s.text(550, 620, "capillaries (green) carry K-DNA, addresses and signals; they store nothing", 10.5, MUTED)
    s.save(OUT / "g01_overview.svg")


# ------------------------------------------------------------------ G2
def fig_lifecycle():
    s = SVG(1100, 580)
    s.text(550, 28, "Atomic knowledge lifecycle — state machine of one slot and one knowledge item", 15, INK, weight="bold")
    cx, cy, R = 400, 300, 200
    st = [("A⁰ empty slot", "empty", "core", 210), ("A⁺ mother/positive", None, "core", 270),
          ("verify ✓", None, "ok", 330), ("AADC  dup?", None, "ring", 15), ("encode K-DNA", None, "fil", 60),
          ("A⁻ dormant + KDAC", "neg", "store", 110), ("A⁰* recalled copy", None, "fil", 160)]
    pos = []
    for name, state, kind, ang in st:
        x, y = cx + R * math.cos(math.radians(ang)), cy + R * math.sin(math.radians(ang))
        pos.append((x, y))
        atom(s, x, y, 22, kind, state=state)
        s.text(x, y + 44, name, 11, C[kind], weight="bold")
    for i in range(len(pos)):
        (x1, y1), (x2, y2) = pos[i], pos[(i + 1) % len(pos)]
        d = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / d, (y2 - y1) / d
        capillary(s, x1 + ux * 30, y1 + uy * 30, x2 - ux * 30, y2 - uy * 30, -22,
                  kind="fil" if i in (4, 5) else "core")
    s.text(cx, cy - 8, "evict payload only", 11, INK, weight="bold")
    s.text(cx, cy + 10, "after COMMIT", 11, INK, weight="bold")
    s.text(cx, cy + 30, "structure of the slot is kept", 9.8, MUTED)
    # جدول الحالات
    x0 = 700
    s.rect(x0, 80, 380, 410, C["grey"], PAPER, r=10)
    s.text(x0 + 190, 104, "Invariants enforced by code", 12.5, INK, weight="bold")
    rows = [("I1", "occupied(t) ≤ K_max for all t"), ("I2", "K is durable from BEGIN onward"),
            ("I3", "evict(A⁺) ⇒ COMMIT(K) logged"), ("I4", "Decode(Encode(K)) = K, else error"),
            ("I5", "one canonical atom per semantic key"), ("I6", "conflict ⇒ red, never silent merge"),
            ("I7", "correction = new version, old bytes kept"), ("I8", "rollback restores previous version"),
            ("I9", "recall never mutates A⁻")]
    for i, (k, t) in enumerate(rows):
        y = 130 + i * 39
        s.rect(x0 + 16, y, 40, 28, C["ring"], C["ring"], r=5, sw=0.8)
        s.text(x0 + 36, y + 19, k, 11, PAPER, weight="bold")
        s.text(x0 + 68, y + 19, t, 11, INK, anchor="start", font=MONO)
    s.text(550, 566, "N_total = N_active + N_dormant ,   N_active(t) ≤ K_max   while   N_dormant grows without bound in θ", 11.5, INK, font=MONO)
    s.save(OUT / "g02_lifecycle.svg")


# ------------------------------------------------------------------ G3
def fig_kdna():
    s = SVG(1100, 430)
    s.text(550, 28, "K-DNA binary layout (big-endian) and decoding checks", 15, INK, weight="bold")
    fields = [("MAGIC", "'KDNA'", 4, "grey"), ("ver", "0x01", 1, "grey"), ("codec", "0|1|2", 1, "ring"),
              ("len", "uint32 n", 4, "ring"), ("SHA-256(raw)", "32 bytes", 32, "ok"), ("payload", "deflate(raw ; zdict)", 40, "store")]
    x, scale = 40, 1020 / 82
    off = 0
    for name, v, n, k in fields:
        w = n * scale
        s.rect(x, 70, w, 70, C[k], C[k + "_bg"], r=2, sw=1.2)
        s.text(x + w / 2, 98, name, 11 if w > 40 else 9, C[k], weight="bold")
        s.text(x + w / 2, 118, v, 9.5 if w > 40 else 8, INK, font=MONO)
        s.text(x, 158, str(off), 9, MUTED, font=MONO)
        off += n; x += w
    s.text(x - 4, 158, "42 + |payload|", 9, MUTED, font=MONO, anchor="end")
    # الخام القانوني
    s.rect(40, 190, 500, 200, C["store"], PAPER, r=8)
    s.text(290, 212, "raw = canonical JSON (sorted keys)", 12, C["store"], weight="bold")
    s.lines(60, 238, ['{"block":"programming","cell":"systems",', ' "conditions":[],"kind":"fact",',
                      ' "relation":"isolation level",', ' "subject":"Pulythzen database engine",',
                      ' "value":"Odaru97","version":2, ...}'], 10.5, INK, anchor="start", font=MONO, lh=19)
    s.text(290, 372, "same K ⇒ same bytes ⇒ same hash (deterministic)", 10, MUTED, italic=True)
    s.rect(580, 190, 480, 200, C["ok"], PAPER, r=8)
    s.text(820, 212, "decode(blob)", 12, C["ok"], weight="bold")
    steps = ["1  check MAGIC, ver", "2  inflate payload with codec (and zdict)", "3  require |raw| = n",
             "4  require SHA-256(raw) = digest", "5  parse → K ;  any failure ⇒ IntegrityError",
             "   ⇒ atom marked red, never served"]
    s.lines(600, 240, steps, 11, INK, anchor="start", font=MONO, lh=22)
    capillary(s, 540, 290, 580, 290, 0, kind="ok")
    s.save(OUT / "g03_kdna.svg")


def _e15_line():
    import json
    p = OUT.parent.parent / "results" / "v04_cpu.json"
    r = json.loads(p.read_text(encoding="utf-8"))["E15"]["per_seed"]
    t, lost, inc = sum(x["trials"] for x in r), sum(x["lost"] for x in r), sum(x["inconsistent"] for x in r)
    return f"measured (E15): {t:,} random crashes over {len(r)} seeds → {lost} knowledge lost, {inc} inconsistent states"


# ------------------------------------------------------------------ G4
def fig_migration():
    s = SVG(1100, 470)
    s.text(550, 28, "Migration transaction with crash points — where K lives at every instant", 15, INK, weight="bold")
    steps = ["encode", "BEGIN(K)", "append A⁻", "read-back ✓", "index KDAC", "COMMIT", "evict A⁺"]
    x0, dx = 90, 150
    for i, st in enumerate(steps):
        x = x0 + i * dx
        s.circle(x, 90, 18, C["core"], C["core_bg"])
        s.text(x, 95, str(i), 12, C["core"], weight="bold")
        s.text(x, 128, st, 11, INK, weight="bold")
        if i:
            s.line(x - dx + 18, 90, x - 18, 90, C["core"], 1.5, arrow=True, marker="ah_core")
        if 1 <= i <= 5:
            s.line(x + dx / 2, 60, x + dx / 2, 400, C["bad"], 1, dash="3 3")
            s.text(x + dx / 2, 56, "✕", 12, C["bad"], weight="bold")
    lanes = [("A⁺ slot (RAM)", "core", 0, 6), ("journal BEGIN record", "grey", 1, 5),
             ("A⁻ bytes", "store", 2, 7), ("KDAC entry", "ring", 4, 7)]
    for j, (name, k, a, b) in enumerate(lanes):
        y = 178 + j * 52
        xa = x0 + a * dx
        xb = x0 + b * dx if b < 7 else 1070
        s.rect(xa, y, xb - xa, 26, C[k], C[k + "_bg"], r=4)
        s.text(xa + 8, y + 17, name, 10.5, C[k], anchor="start", weight="bold")
    s.rect(60, 395, 990, 54, C["ok"], C["ok_bg"], r=8)
    s.lines(555, 416, ["Union of durable lanes covers every crash point ✕ ⇒ recover(): COMMIT if indexed, else redo from BEGIN",
                       _e15_line()], 11, INK, lh=18)
    s.save(OUT / "g04_migration.svg")


# ------------------------------------------------------------------ G5
def fig_routing():
    s = SVG(1100, 470)
    s.text(550, 28, "Hierarchical semantic routing — sum instead of product", 15, INK, weight="bold")
    root = (550, 80)
    s.circle(*root, 22, C["core"], C["core_bg"]); s.text(550, 85, "X", 13, C["core"], weight="bold")
    bxs = [150 + i * 160 for i in range(6)]
    for i, bx in enumerate(bxs):
        on = i == 4
        k = "fil" if on else "grey"
        s.line(root[0], root[1] + 22, bx, 168, C[k], 2.2 if on else 0.9)
        s.circle(bx, 180, 14, C[k], C[k + "_bg"]); s.text(bx, 184, f"B{i + 1}", 9, C[k], weight="bold")
        if on:
            for j, cx in enumerate((bx - 60, bx, bx + 60)):
                o2 = j == 1
                k2 = "fil" if o2 else "grey"
                s.line(bx, 194, cx, 266, C[k2], 2.2 if o2 else 0.9)
                s.circle(cx, 278, 12, C[k2], C[k2 + "_bg"]); s.text(cx, 282, f"C{j + 1}", 8.5, C[k2], weight="bold")
                if o2:
                    for t, sx in enumerate((cx - 30, cx + 30)):
                        o3 = t == 0
                        k3 = "fil" if o3 else "grey"
                        s.line(cx, 290, sx, 350, C[k3], 2.2 if o3 else 0.9)
                        s.circle(sx, 362, 11, C["violet"], PAPER, dash="2 2")
                        if o3:
                            for a, ax in enumerate((sx - 24, sx, sx + 24)):
                                atom(s, ax, 410, 7, "store", state="neg")
                                s.line(sx, 373, ax, 402, C["fil"], 1.2)
    s.rect(40, 230, 330, 150, C["grey"], PAPER, r=8)
    s.lines(55, 255, ["flat:  score all stems", "  cost = B·C·S", "hierarchical (beam w):",
                      "  cost ≈ B + w·C + w²·S", "errors compound: P = p_B · p_C · p_S", "beam w = 2 recovers top-1 accuracy"],
            11, INK, anchor="start", font=MONO, lh=21)
    s.text(550, 455, "then the stem's address table resolves the entity → atom addresses (exact lookup, O(1))", 10.5, MUTED)
    s.save(OUT / "g05_routing.svg")


# ------------------------------------------------------------------ G6
def fig_localization():
    s = SVG(1100, 470)
    s.text(550, 28, "Error localization through the answer trace τ and atom correction (Δθ = 0)", 15, INK, weight="bold")
    s.rect(40, 70, 220, 120, C["core"], C["core_bg"], r=10)
    s.lines(150, 98, ["question q", "→ DCW + 1B reasoner", "answer y (wrong)", "τ(y) = {a₁, a₂, a₃}"], 11, INK, lh=22)
    xs = [380, 500, 620]
    for i, x in enumerate(xs):
        bad = i == 1
        atom(s, x, 130, 22, "bad" if bad else "store", label=f"a{i + 1} v{2 if bad else 1}")
        capillary(s, 260, 130, x - 26, 130, -25 + i * 20, kind="fil", sw=1.2)
    s.rect(720, 70, 340, 120, C["ring"], C["ring_bg"], r=10)
    s.lines(890, 98, ["verification loop", "check only atoms in τ", "against trusted source", "mismatch ⇒ status red"], 11, INK, lh=22)
    capillary(s, 642, 130, 718, 130, 0, kind="ring")
    # التصحيح
    s.rect(200, 250, 700, 150, C["ok"], PAPER, r=10)
    s.text(550, 274, "Knowledge correction transaction", 12.5, C["ok"], weight="bold")
    seq = [("red atom", "bad"), ("new version", "ring"), ("COMMIT", "core"), ("invalidate A⁰*", "fil"), ("re-ask → green", "ok")]
    for i, (t, k) in enumerate(seq):
        x = 260 + i * 145
        s.rect(x - 60, 300, 120, 40, C[k], C[k + "_bg"], r=6)
        s.text(x, 325, t, 10.5, C[k], weight="bold")
        if i:
            s.line(x - 85, 320, x - 62, 320, INK, 1.3, arrow=True)
    s.text(550, 375, "old bytes stay in A⁻ ⇒ rollback is an index operation, not retraining", 10.5, MUTED)
    s.text(550, 440, "localization cost = |τ| atoms checked per wrong answer, independent of the total number of atoms", 11, INK, font=MONO)
    s.save(OUT / "g06_localization.svg")


if __name__ == "__main__":
    for f in (fig_overview, fig_lifecycle, fig_kdna, fig_migration, fig_routing, fig_localization):
        f()
    print("figures ok")
