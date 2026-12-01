"""العنوان المعرفي الهرمي: بلوك ← خلية ← خلية جذعية ← ذرة (B01.C03.S02.A000001)."""
from dataclasses import dataclass
import re

_PAT = re.compile(r"^B(\d{2})\.C(\d{2})\.S(\d{2})\.A(\d{6})$")


@dataclass(frozen=True, order=True)
class Address:
    block: int
    cell: int
    stem: int
    atom: int

    def __str__(self):
        return f"B{self.block:02d}.C{self.cell:02d}.S{self.stem:02d}.A{self.atom:06d}"

    @property
    def stem_key(self):
        return (self.block, self.cell, self.stem)

    @classmethod
    def parse(cls, s: str) -> "Address":
        m = _PAT.match(s)
        if not m:
            raise ValueError(f"عنوان غير صالح: {s}")
        return cls(*(int(g) for g in m.groups()))
