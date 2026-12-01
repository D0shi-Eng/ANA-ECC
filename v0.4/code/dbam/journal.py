"""سجل الكتابة المسبقة (WAL) لحلقة الترحيل: يضمن عدم ضياع المعرفة عند أي انقطاع.

ثابت السلامة: من لحظة BEGIN تكون المعرفة محفوظة في وسط دائم واحد على الأقل
(السجل حتى COMMIT، ثم المقطع + الفهرس)، والحذف من A⁺ لا يحدث إلا بعد COMMIT.
"""
import json
import os
from pathlib import Path


class Journal:
    def __init__(self, root: Path, durable: bool = False):
        self.path = Path(root) / "journal.jsonl"
        self.path.touch(exist_ok=True)
        self.durable = durable

    def write(self, rec: dict):
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            if self.durable:
                f.flush(); os.fsync(f.fileno())

    def records(self):
        with open(self.path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        yield json.loads(line)
                    except json.JSONDecodeError:
                        return  # سطر أخير مبتور بسبب الانقطاع: يُتجاهل

    def pending(self) -> dict:
        """معاملات بدأت ولم تُعتمد: txid -> سجل BEGIN."""
        open_ = {}
        for r in self.records():
            if r["phase"] == "BEGIN":
                open_[r["tx"]] = r
            elif r["phase"] in ("COMMIT", "ABORT"):
                open_.pop(r["tx"], None)
        return open_
