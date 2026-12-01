"""المساحة النشطة: ميزانية ثابتة K_max من الفتحات (الذرات الموجبة A⁺ والفارغة A⁰).

- A⁺ : تحمل معرفة قيد التعلم (حمولة أصلية لم تُرحَّل بعد).
- A⁰ : فارغة، أو تحمل نسخة مُعاد تنشيطها مؤقتًا من ذرة سالبة.
البنية الوظيفية للفتحة لا تُحذف أبدًا؛ تُحذف الحمولة فقط فتعود الفتحة A⁰.
الثابت: عدد الفتحات المشغولة ≤ K_max في كل لحظة (يُفرض هنا لا يُفترض).
"""
from collections import OrderedDict
from dataclasses import dataclass

EMPTY, POSITIVE, RECALLED = "A0", "A+", "A0*"


class BudgetExceeded(Exception):
    pass


@dataclass
class Slot:
    sid: int
    state: str = EMPTY
    payload: object = None
    addr: str | None = None
    pins: int = 0


class ActivePool:
    def __init__(self, k_max: int):
        self.k_max = k_max
        self.slots = [Slot(i) for i in range(k_max)]
        self._recalled = OrderedDict()   # addr -> sid (ترتيب LRU لنسخ إعادة التنشيط)
        self.peak = 0
        self.stats = {"evictions": 0, "recall_hits": 0, "recall_misses": 0, "lru_drops": 0}

    # ------------------------------------------------------------------ داخلي
    def occupied(self) -> int:
        return sum(s.state != EMPTY for s in self.slots)

    def _track(self):
        self.peak = max(self.peak, self.occupied())

    def _free_slot(self) -> Slot:
        for s in self.slots:
            if s.state == EMPTY:
                return s
        # لا فتحة فارغة: أسقط أقدم نسخة مُعاد تنشيطها غير مثبتة (نسخة، فلا فقدان)
        for addr, sid in list(self._recalled.items()):
            s = self.slots[sid]
            if s.pins == 0:
                self._clear(s)
                self.stats["lru_drops"] += 1
                return s
        raise BudgetExceeded(f"كل الفتحات الـ{self.k_max} مشغولة أو مثبتة")

    def _clear(self, s: Slot):
        if s.state == RECALLED:
            self._recalled.pop(s.addr, None)
        s.state, s.payload, s.addr, s.pins = EMPTY, None, None, 0

    # ------------------------------------------------------------------ A⁺
    def admit(self, payload) -> Slot:
        """الذرة الأم تستقبل معرفة جديدة في فتحة موجبة."""
        s = self._free_slot()
        s.state, s.payload = POSITIVE, payload
        self._track()
        return s

    def evict(self, s: Slot):
        """حلقة الحذف: تُفرغ الحمولة بعد اكتمال الترحيل (يتحقق المستدعي من COMMIT)."""
        assert s.state == POSITIVE and s.pins == 0, "لا يُحذف إلا A⁺ غير مستخدم"
        self._clear(s)
        self.stats["evictions"] += 1

    # ------------------------------------------------------------------ A⁰*
    def recall(self, addr: str, loader) -> Slot:
        """إعادة التنشيط: نسخة مؤقتة في A⁰؛ المرجع في A⁻ لا يُمس."""
        if addr in self._recalled:
            s = self.slots[self._recalled[addr]]
            self._recalled.move_to_end(addr)
            self.stats["recall_hits"] += 1
        else:
            s = self._free_slot()
            s.state, s.payload, s.addr = RECALLED, loader(addr), addr
            self._recalled[addr] = s.sid
            self.stats["recall_misses"] += 1
        s.pins += 1
        self._track()
        return s

    def release(self, s: Slot):
        s.pins = max(0, s.pins - 1)

    def drop_recalled(self):
        """تحرير كل النسخ النشطة بعد انتهاء المهمة."""
        for addr, sid in list(self._recalled.items()):
            if self.slots[sid].pins == 0:
                self._clear(self.slots[sid])

    def invalidate(self, addr: str):
        """عند تصحيح ذرة: تُسقط نسختها النشطة القديمة لتُقرأ الجديدة."""
        if addr in self._recalled:
            s = self.slots[self._recalled[addr]]
            if s.pins == 0:
                self._clear(s)
