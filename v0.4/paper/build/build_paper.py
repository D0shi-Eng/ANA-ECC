"""يجمع الورقتين (EN/AR) من القوالب، يملأ الأرقام من النتائج، ويطبع PDF عبر Edge بلا واجهة.

كل [[مفتاح]] يُستبدل من numbers.collect(); أي مفتاح مفقود يوقف البناء (لا أرقام يدوية).
"""
import re
import subprocess
import sys
from pathlib import Path

from paper_numbers import collect

B = Path(__file__).resolve().parent
P = B.parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


def fill(text, N):
    missing = sorted(set(re.findall(r"\[\[(\w+)\]\]", text)) - set(N))
    if missing:
        sys.exit(f"مفاتيح مفقودة: {missing}")
    return re.sub(r"\[\[(\w+)\]\]", lambda m: N[m.group(1)], text)


def build(lang, N):
    parts = [f"tmpl_{lang}_head.html", f"tmpl_{lang}_body.html", f"tmpl_{lang}_results.html", "tmpl_refs.html"]
    html = "".join((B / p).read_text(encoding="utf-8") for p in parts) + "\n</main>\n</body>\n</html>\n"
    out = P / f"ANA-ECC_v0.4_{lang.upper()}.html"
    out.write_text(fill(html, N), encoding="utf-8")
    pdf = out.with_suffix(".pdf")
    subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf}", out.as_uri()], check=True, capture_output=True)
    print(lang, out.name, pdf.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    N = collect()
    for lang in ("en", "ar"):
        build(lang, N)
