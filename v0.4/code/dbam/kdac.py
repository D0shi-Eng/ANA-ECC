"""حلقة حفظ العناوين KDAC: الفهرس الدائم الذي يربط العنوان بموقع K-DNA وإصداره وحالته.

الحالة: green (معتمدة) | red (مشتبه بها) — كل تغيير سطر جديد، فالتاريخ كامل.
"""
import json
from pathlib import Path

from .address import Address


class AddressIndex:
    def __init__(self, root: Path):
        self.path = Path(root) / "index.jsonl"
        self.path.touch(exist_ok=True)
        self.latest: dict[str, dict] = {}
        self.history: dict[str, list] = {}
        self.by_key: dict[str, str] = {}   # المفتاح الدلالي -> العنوان (لحلقة منع التكرار)
        self.counters: dict[tuple, int] = {}  # آخر رقم ذرة لكل خلية جذعية
        self._load()
        self._f = open(self.path, "a", encoding="utf-8")

    def _load(self):
        with open(self.path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    self._apply(json.loads(line))
                except json.JSONDecodeError:
                    break

    def _apply(self, e: dict):
        a = e["addr"]
        if e.get("op") == "rollback":
            self.history[a].pop()
            self.latest[a] = self.history[a][-1]
        elif e.get("op") == "status":
            self.latest[a] = {**self.latest[a], "status": e["status"]}
            self.history[a][-1] = self.latest[a]
        else:
            self.history.setdefault(a, []).append(e)
            self.latest[a] = e
            self.by_key[e["key"]] = a
            ad = Address.parse(a)
            self.counters[ad.stem_key] = max(self.counters.get(ad.stem_key, 0), ad.atom)

    def put(self, e: dict):
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
        self._apply(e)

    def set_status(self, addr: str, status: str):
        self.put({"addr": addr, "op": "status", "status": status})

    def rollback(self, addr: str):
        if len(self.history.get(addr, [])) < 2:
            raise ValueError("لا يوجد إصدار سابق")
        self.put({"addr": addr, "op": "rollback"})

    def lookup(self, addr) -> dict:
        return self.latest[str(addr)]

    def find_key(self, key: str):
        return self.by_key.get(key)

    def addresses(self):
        return list(self.latest)

    def next_atom_number(self, stem_key) -> int:
        return self.counters.get(stem_key, 0) + 1

    def __len__(self):
        return len(self.latest)
