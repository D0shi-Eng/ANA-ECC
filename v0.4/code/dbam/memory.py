"""الذاكرة الذرية الديناميكية ثنائية الحالة DBAM: تنسيق دورة حياة المعرفة كاملة.

اكتساب → تحقق → منع تكرار (AADC) → ترميز K-DNA → ترحيل → تحقق من الحفظ
→ عنونة (KDAC) → اعتماد → حذف آمن من A⁺ → إعادة تنشيط عند الطلب → تحرير.
كل خطوة نقطة انقطاع محتملة؛ `recover()` يعيد النظام إلى حالة متسقة بلا فقدان.
"""
import json
from pathlib import Path

from . import kdna
from .active import ActivePool
from .address import Address
from .dormant import DormantStore
from .journal import Journal
from .kdac import AddressIndex
from .knowledge import Knowledge

STEPS = ("begin", "stored", "readback", "indexed", "commit", "evicted")


class Crash(Exception):
    """انقطاع مُحاكى (لاختبار ثابت عدم الفقدان)."""


class AtomicMemory:
    def __init__(self, root, k_max=64, verifier=None, zdict=None, durable=False, taxonomy=None):
        self.root = Path(root)
        self.store = DormantStore(self.root, durable)
        self.journal = Journal(self.root, durable)
        self.index = AddressIndex(self.root)
        self.pool = ActivePool(k_max)
        self.verifier = verifier or (lambda k: True)
        self.zdict = zdict
        self.taxonomy = taxonomy or {}   # (block, cell, stem) نصية -> أرقام
        self.crash_at = None
        self._tx = sum(1 for _ in self.journal.records())
        self.stats = {"acquired": 0, "rejected": 0, "duplicate": 0, "conflict": 0,
                      "corrected": 0, "migrated": 0, "integrity_fail": 0}
        self.recovered = self.recover()   # أي معاملة معلقة من انقطاع سابق تُستكمل أولًا

    # ------------------------------------------------------------ مساعدات
    def _step(self, name):
        if self.crash_at == name:
            self.crash_at = None
            raise Crash(name)

    def _stem_numbers(self, k: Knowledge):
        key = (k.block, k.cell, k.stem)
        if key not in self.taxonomy:
            b = sorted({t[0] for t in self.taxonomy} | {k.block}).index(k.block) + 1
            cells = {t[1] for t in self.taxonomy if t[0] == k.block} | {k.cell}
            stems = {t[2] for t in self.taxonomy if t[:2] == (k.block, k.cell)} | {k.stem}
            self.taxonomy[key] = (b, sorted(cells).index(k.cell) + 1, sorted(stems).index(k.stem) + 1)
        return self.taxonomy[key]

    @staticmethod
    def key_of(k: Knowledge) -> str:
        return json.dumps(k.semantic_key(), ensure_ascii=False)

    # ------------------------------------------------------------ الاكتساب
    def acquire(self, k: Knowledge, allow_correction=False) -> tuple[str, str | None]:
        """يعيد (النتيجة، العنوان): new | duplicate | conflict | corrected | rejected."""
        slot = self.pool.admit(k)                         # الذرة الأم → A⁺
        try:
            if not self.verifier(k):                      # حلقة التحقق
                self.stats["rejected"] += 1
                return "rejected", None
            k.verified = True
            key = self.key_of(k)
            existing = self.index.find_key(key)           # AADC
            if existing:
                old = self.read(existing)
                if old.value == k.value:
                    self.stats["duplicate"] += 1
                    return "duplicate", existing
                if not allow_correction:
                    self.stats["conflict"] += 1
                    self.index.set_status(existing, "red")
                    return "conflict", existing
                k.version = old.version + 1
                addr = existing
                outcome = "corrected"
            else:
                b, c, s = self._stem_numbers(k)
                addr = str(Address(b, c, s, self.index.next_atom_number((b, c, s))))
                outcome = "new"
            self._migrate(k, addr, key, slot.sid)
            if outcome == "corrected":
                self.stats["corrected"] += 1
                self.pool.invalidate(addr)
            self.stats["acquired"] += 1
            return outcome, addr
        finally:
            if slot.state == "A+":
                self.pool.evict(slot)                     # حلقة الحذف (بعد COMMIT أو رفض)

    def _migrate(self, k: Knowledge, addr: str, key: str, sid: int):
        self._tx += 1
        tx = self._tx
        blob = kdna.encode(k, self.zdict)                 # حلقة الترميز
        self.journal.write({"tx": tx, "phase": "BEGIN", "addr": addr, "key": key,
                            "k": k.to_canonical().decode()})
        self._step("begin")
        off, n = self.store.append(blob)                  # حلقة الترحيل → A⁻
        self._step("stored")
        if kdna.decode(self.store.read(off, n), self.zdict) != k:   # سلامة الحفظ
            self.stats["integrity_fail"] += 1
            self.journal.write({"tx": tx, "phase": "ABORT"})
            raise kdna.IntegrityError("فشل التحقق بعد الكتابة")
        self._step("readback")
        self.index.put({"addr": addr, "key": key, "off": off, "len": n,    # KDAC
                        "fp": kdna.fingerprint(blob).hex(), "ver": k.version,
                        "status": "green", "src_slot": sid})
        self._step("indexed")
        self.journal.write({"tx": tx, "phase": "COMMIT"})
        self._step("commit")
        self.stats["migrated"] += 1

    # ------------------------------------------------------------ الاسترجاع
    def read(self, addr) -> Knowledge:
        e = self.index.lookup(addr)
        try:
            return kdna.decode(self.store.read(e["off"], e["len"]), self.zdict)
        except kdna.IntegrityError:
            self.stats["integrity_fail"] += 1
            self.index.set_status(str(addr), "red")       # تمييز أحمر للفحص
            raise

    def recall(self, addr):
        """حلقة إعادة التنشيط: نسخة مؤقتة في A⁰ تُحرَّر بـ release."""
        return self.pool.recall(str(addr), self.read)

    def release(self, slot):
        self.pool.release(slot)

    # ------------------------------------------------------------ التصحيح
    def correct(self, k: Knowledge):
        return self.acquire(k, allow_correction=True)

    def rollback(self, addr: str):
        """حلقة الاسترداد: العودة للإصدار السابق (البايتات القديمة ما زالت في A⁻)."""
        self.index.rollback(addr)
        self.pool.invalidate(addr)

    # ------------------------------------------------------------ الاستعادة
    def recover(self) -> int:
        """يعيد تنفيذ المعاملات غير المعتمدة من سجل BEGIN (الحمولة محفوظة فيه)."""
        redone = 0
        for tx, rec in self.journal.pending().items():
            k = Knowledge.from_canonical(rec["k"].encode())
            cur = self.index.latest.get(rec["addr"])
            if cur and cur["ver"] >= k.version:
                self.journal.write({"tx": tx, "phase": "COMMIT"})   # فُهرست قبل الانقطاع
            else:
                self.journal.write({"tx": tx, "phase": "ABORT"})
                self._migrate(k, rec["addr"], rec["key"], -1)
                redone += 1
        return redone

    # ------------------------------------------------------------ القياس
    def footprint(self) -> dict:
        return {"atoms": len(self.index), "dormant_bytes": self.store.size_bytes(),
                "active_occupied": self.pool.occupied(), "active_peak": self.pool.peak,
                "k_max": self.pool.k_max}
