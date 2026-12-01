"""الخلية الفارغة (DCW): تبدأ كل طلب فارغة، توجّه، تستدعي الذرات عبر العناوين، وتتبع العلاقات.

لا تحمل معرفة دائمة: كل ما يدخل السياق نسخة A⁰ مؤقتة تُحرَّر بعد الإجابة،
وكل إجابة تحمل أثرًا τ بعناوين الذرات وإصداراتها (أساس تحديد موقع الخطأ).
"""
import json
from collections import defaultdict

from .knowledge import norm_text


class Workspace:
    def __init__(self, memory, router, max_hops=2):
        self.m, self.router, self.max_hops = memory, router, max_hops
        self.by_stem = defaultdict(lambda: defaultdict(list))   # stem -> subject -> [addr]
        self.by_subject = defaultdict(list)
        self.relation_of = {}                                     # addr -> العلاقة المُطبَّعة
        for key, addr in memory.index.by_key.items():
            subj, rel = json.loads(key)[:2]
            self.relation_of[addr] = rel
            k = memory.read(addr)
            self.by_stem[(k.block, k.cell, k.stem)][subj].append(addr)
            self.by_subject[subj].append(addr)

    def _match(self, q, stems):
        qn = norm_text(q)
        hits = []
        for st in stems:
            for subj, addrs in self.by_stem[st].items():
                if subj in qn:
                    hits.append((len(subj), addrs))
        hits.sort(key=lambda h: -h[0])
        return hits[0][1] if hits else []

    def _select(self, qn, addrs):
        """التوجيه على مستوى الذرة: أبقِ الذرات التي تُذكر علاقتها في الطلب (وإلا كلها)."""
        hit = [a for a in addrs if (self.relation_of.get(a) or "#") in qn]
        return hit or list(addrs)

    def gather(self, question, beam=2, atom_level=True):
        """يعيد (الذرات المستدعاة، الأثر τ، عدد مقارنات التوجيه)."""
        qn = norm_text(question)
        pick = (lambda a: self._select(qn, a)) if atom_level else list
        stems, cost = self.router.route(question, top=2, beam=beam)
        frontier = pick(self._match(question, stems))
        slots, trace, seen = [], [], set()
        for _hop in range(self.max_hops):
            nxt = []
            for a in frontier:
                if a in seen:
                    continue
                seen.add(a)
                s = self.m.recall(a)
                slots.append(s)
                trace.append((a, s.payload.version))
                linked = norm_text(str(s.payload.value))      # اتباع العلاقة: القيمة كيان معنون؟
                nxt += pick(self.by_subject.get(linked, []))
            frontier = nxt
            if not frontier:
                break
        atoms = [s.payload for s in slots]
        for s in slots:
            self.m.release(s)
        return atoms, trace, cost

    def finish(self):
        """تحرير المساحة النشطة بعد المهمة؛ المراجع في A⁻ باقية."""
        self.m.pool.drop_recalled()
