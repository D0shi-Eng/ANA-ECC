"""المعرفة المنظمة K: الوحدة التي تُرمَّز إلى K-DNA وتُحفظ في ذرة سالبة."""
from dataclasses import dataclass, field, asdict
import json
import unicodedata


def norm_text(s: str) -> str:
    """تطبيع لفظي فقط (حالة الأحرف والمسافات وNFKC) — لا يمس المعنى."""
    s = unicodedata.normalize("NFKC", str(s)).lower()
    return " ".join(s.replace("_", " ").split())


@dataclass
class Knowledge:
    subject: str            # الكيان
    relation: str           # الخاصية/العلاقة
    value: object           # القيمة (أو قاعدة قابلة لإعادة البناء)
    kind: str = "fact"      # fact | rule | constant | procedure
    conditions: tuple = ()  # شروط التطبيق (جزء من الهوية الدلالية)
    source: str = "seed"
    block: str = ""
    cell: str = ""
    stem: str = ""
    relations: tuple = ()   # عناوين ذرات مرتبطة
    version: int = 1
    verified: bool = False

    def semantic_key(self) -> tuple:
        """هوية المعنى: الكيان + العلاقة + الشروط. لا تُدمج معرفتان إلا إذا تطابقت."""
        return (norm_text(self.subject), norm_text(self.relation),
                tuple(sorted(norm_text(c) for c in self.conditions)))

    def to_canonical(self) -> bytes:
        """تمثيل قانوني حتمي (مفاتيح مرتبة) — أساس شرط Decode(Encode(K)) = K."""
        d = asdict(self)
        d["conditions"] = list(self.conditions)
        d["relations"] = list(self.relations)
        return json.dumps(d, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()

    @classmethod
    def from_canonical(cls, b: bytes) -> "Knowledge":
        d = json.loads(b.decode())
        d["conditions"] = tuple(d["conditions"])
        d["relations"] = tuple(d["relations"])
        return cls(**d)
