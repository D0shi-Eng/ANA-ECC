"""غلاف مقال إكس بنسبة 5:2 (2000×800) يُولَّد كـ SVG ثم يُصوَّر PNG."""
import random
from pathlib import Path

W, H = 2000, 800
rng = random.Random(7)
BG, INK, MUTED = "#0b1220", "#eef3f8", "#8fa3b8"
BLUE, VIOLET, GREEN, ORANGE, RED = "#4ea1e6", "#b07ce0", "#3fc39a", "#f0a04b", "#ef5b5b"
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
     '<defs><radialGradient id="g" cx="0.72" cy="0.5" r="0.6"><stop offset="0" stop-color="#1a2a48"/>'
     f'<stop offset="1" stop-color="{BG}"/></radialGradient>'
     '<filter id="glow"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>',
     f'<rect width="{W}" height="{H}" fill="url(#g)"/>']
# شبكة هندسية خفيفة
for x in range(0, W, 40):
    o.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{H}" stroke="#16243a" stroke-width="1"/>')
for y in range(0, H, 40):
    o.append(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#16243a" stroke-width="1"/>')
# مخزن الذرات: أنوية بذرات
cx0, cy0 = 1440, 400
cores = [(1700, 170), (1830, 400), (1700, 630), (1560, 120), (1560, 680)]
for (x, y) in cores:
    o.append(f'<circle cx="{x}" cy="{y}" r="62" fill="#10233b" stroke="{BLUE}" stroke-width="2.5"/>')
    for k in range(7):
        dx, dy = rng.uniform(-38, 38), rng.uniform(-38, 38)
        col = RED if (x, y) == (1830, 400) and k == 3 else BLUE
        o.append(f'<circle cx="{x + dx:.0f}" cy="{y + dy:.0f}" r="7" fill="{col}" filter="url(#glow)"/>')
    # شعيرات نحو النواة
    import math
    ang = math.atan2(y - cy0, x - cx0)
    sx, sy = cx0 + 205 * math.cos(ang), cy0 + 205 * math.sin(ang)
    ex, ey = x - 62 * math.cos(ang), y - 62 * math.sin(ang)
    o.append(f'<path d="M{sx:.0f},{sy:.0f} L{ex:.0f},{ey:.0f}" '
             f'stroke="{GREEN}" stroke-width="2.5" fill="none" stroke-dasharray="10 7" opacity="0.9"/>')
# الحلقات الرقابية حول النواة
for r, c, op in [(200, ORANGE, .35), (165, ORANGE, .55), (130, VIOLET, .8)]:
    o.append(f'<circle cx="{cx0}" cy="{cy0}" r="{r}" fill="none" stroke="{c}" stroke-width="3" opacity="{op}" stroke-dasharray="{"14 8" if r > 150 else "none"}"/>')
o.append(f'<circle cx="{cx0}" cy="{cy0}" r="95" fill="#1d1430" stroke="{VIOLET}" stroke-width="4" filter="url(#glow)"/>')
o.append(f'<text x="{cx0}" y="{cy0 - 6}" font-family="Segoe UI" font-size="34" font-weight="700" fill="{INK}" text-anchor="middle">ECC</text>')
o.append(f'<text x="{cx0}" y="{cy0 + 30}" font-family="Consolas" font-size="22" fill="{MUTED}" text-anchor="middle">S₀ = {{X}}</text>')
o.append(f'<text x="1830" y="505" font-family="Consolas" font-size="20" fill="{RED}" text-anchor="middle">fault → repair</text>')
# النصوص
t = lambda x, y, s, sz, c, w="400", f="Segoe UI", a="start": o.append(
    f'<text x="{x}" y="{y}" font-family="{f}" font-size="{sz}" font-weight="{w}" fill="{c}" text-anchor="{a}">{s}</text>')
t(110, 190, "ANA-ECC", 120, INK, "800")
t(114, 255, "Atomic Neural Architecture with Empty Cognitive Cores", 40, BLUE, "600")
t(114, 320, "Separate knowledge · Trace errors · Repair locally", 34, MUTED)
t(114, 420, "معمارية عصبية ذرية بأنوية إدراكية فارغة", 58, INK, "700", "Segoe UI")
t(114, 490, "فصل المعرفة · تتبّع الخطأ · الإصلاح الموضعي", 38, MUTED, "400", "Segoe UI")
stats = [("85.1%", "exact fault localization"), ("9.5% → 0%", "silent errors"), ("KEI 1.00", "Δθ = 0")]
for i, (v, l) in enumerate(stats):
    x = 114 + i * 330
    o.append(f'<rect x="{x}" y="560" width="300" height="120" rx="14" fill="#0f1b2e" stroke="#243a58" stroke-width="2"/>')
    t(x + 24, 625, v, 46, GREEN, "700")
    t(x + 24, 662, l, 24, MUTED)
t(114, 750, "Abdulrahman AL-Doshi  ·  v0.3  ·  doi.org/10.5281/zenodo.24635573", 26, MUTED)
o.append("</svg>")
out = Path(__file__).resolve().parents[1] / "figures" / "x_cover.svg"
out.write_text("\n".join(o), encoding="utf-8")
print(out)
