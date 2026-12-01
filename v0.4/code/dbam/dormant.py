"""الذرات السالبة A⁻: مقطع إلحاقي على القرص يحمل كتل K-DNA خاملة.

لا يُعدَّل أي بايت بعد كتابته (append-only)، فالإصدارات القديمة تبقى قابلة للاسترجاع.
الخمول هنا حرفي: لا شيء من هذا الملف يدخل الحوسبة ما لم يُقرأ بعنوانه.
"""
import os
from pathlib import Path


class DormantStore:
    def __init__(self, root: Path, durable: bool = False):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.path = self.root / "atoms.seg"
        self.durable = durable
        self.path.touch(exist_ok=True)
        self._w = open(self.path, "ab")          # مقبض كتابة دائم (تجنب كلفة الفتح لكل ذرة)
        self._r = open(self.path, "rb")

    def append(self, blob: bytes) -> tuple[int, int]:
        self._w.seek(0, os.SEEK_END)
        off = self._w.tell()
        self._w.write(blob)
        self._w.flush()                          # مرئي لأي قارئ/عملية لاحقة
        if self.durable:
            os.fsync(self._w.fileno())
        return off, len(blob)

    def read(self, off: int, n: int) -> bytes:
        self._r.seek(off)
        return self._r.read(n)

    def size_bytes(self) -> int:
        return self.path.stat().st_size

    def close(self):
        self._w.close(); self._r.close()

    def corrupt(self, off: int, flip_at: int = 0):
        """لحقن الأعطال في التجارب فقط: يقلب بتًا واحدًا داخل كتلة."""
        with open(self.path, "r+b") as f:
            f.seek(off + flip_at)
            b = f.read(1)
            f.seek(off + flip_at)
            f.write(bytes([b[0] ^ 0x01]))
