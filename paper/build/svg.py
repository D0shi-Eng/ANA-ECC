"""أدوات رسم SVG هندسية بسيطة ودقيقة (بدون مكتبات خارجية)."""
from html import escape

INK = "#1b2430"
MUTED = "#5b6676"
LINE = "#8a94a3"
PAPER = "#ffffff"
C = {  # ألوان المكونات (متسقة في كل الأشكال)
    "store": "#2f6f9f", "store_bg": "#e8f1f8",
    "core": "#8a4b9e", "core_bg": "#f3eaf6",
    "fil": "#2c8a6a", "fil_bg": "#e6f4ee",
    "ring": "#b5651d", "ring_bg": "#fbf0e4",
    "tool": "#5a6b2a", "tool_bg": "#eff3e2",
    "bad": "#c0392b", "bad_bg": "#fbe9e7",
    "warn": "#c9a000", "warn_bg": "#fdf7dc",
    "ok": "#2e7d32", "ok_bg": "#e8f5e9",
    "grey": "#7d8794", "grey_bg": "#f1f3f5",
    "blue": "#1f5fbf", "violet": "#6a3fb5", "orange": "#d9731a",
}
FONT = "Segoe UI, Arial, sans-serif"
MONO = "Consolas, 'Courier New', monospace"


class SVG:
    def __init__(self, w, h):
        self.w, self.h, self.items = w, h, []
        self.items.append(
            '<defs>'
            f'<marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker>'
            f'<marker id="ahm" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{MUTED}"/></marker>'
            + "".join(f'<marker id="ah_{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{v}"/></marker>'
                      for k, v in C.items() if not k.endswith("_bg"))
            + '<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="#c9ced6" stroke-width="1.2"/></pattern>'
            + '</defs>')

    def raw(self, s):
        self.items.append(s)

    def rect(self, x, y, w, h, stroke=INK, fill="none", r=6, sw=1.4, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def circle(self, cx, cy, r, stroke=INK, fill="none", sw=1.4, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.items.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def text(self, x, y, s, size=12, color=INK, anchor="middle", weight="normal", font=FONT, italic=False):
        st = ' font-style="italic"' if italic else ""
        self.items.append(f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}"{st}>{escape(s)}</text>')

    def lines(self, x, y, rows, size=11, color=INK, anchor="middle", lh=None, font=FONT, weight="normal"):
        lh = lh or size * 1.3
        for i, r in enumerate(rows):
            self.text(x, y + i * lh, r, size, color, anchor, weight, font)

    def line(self, x1, y1, x2, y2, color=INK, sw=1.4, arrow=False, dash=None, marker="ah", both=False):
        m = f' marker-end="url(#{marker})"' if arrow else ""
        if both:
            m += f' marker-start="url(#{marker})"'
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.items.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{sw}"{m}{d}/>')

    def path(self, d, color=INK, sw=1.4, arrow=False, fill="none", dash=None, marker="ah"):
        m = f' marker-end="url(#{marker})"' if arrow else ""
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.items.append(f'<path d="{d}" stroke="{color}" stroke-width="{sw}" fill="{fill}"{m}{da}/>')

    def box(self, x, y, w, h, title, rows=(), kind="store", tsize=12.5, rsize=10.5, mono=False):
        self.rect(x, y, w, h, C[kind], C[kind + "_bg"])
        self.text(x + w / 2, y + 18, title, tsize, C[kind], weight="bold")
        self.lines(x + w / 2, y + 35, rows, rsize, INK, font=MONO if mono else FONT)

    def tag(self, x, y, s, kind="store", size=10):
        w = 7 + len(s) * size * 0.58
        self.rect(x - w / 2, y - size, w, size * 1.6, C[kind], PAPER, r=3, sw=1)
        self.text(x, y + size * 0.3, s, size, C[kind], weight="bold")

    def num(self, x, y, n, kind="ring"):
        self.circle(x, y, 9, C[kind], C[kind], sw=1)
        self.text(x, y + 4, str(n), 10.5, PAPER, weight="bold")

    def save(self, path):
        body = "\n".join(self.items)
        with open(path, "w", encoding="utf-8") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}">'
                    f'<rect width="100%" height="100%" fill="{PAPER}"/>{body}</svg>')
