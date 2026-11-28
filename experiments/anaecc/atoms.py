"""الذرات المعرفية ومخزنها ذو الإصدارات (بيانات وليست معاملات قابلة للتدريب)."""
from dataclasses import dataclass, field


@dataclass
class Atom:
    id: str
    kind: str          # fact | equation | constant
    block: str
    core: str
    value: object
    confidence: float = 1.0
    provenance: str = "seed"
    version: int = 1
    history: list = field(default_factory=list)


class AtomStore:
    """مخزن عنونة مباشرة: كل تعديل يُسجَّل ويمكن التراجع عنه."""

    def __init__(self):
        self._atoms = {}

    def add(self, atom: Atom):
        self._atoms[atom.id] = atom

    def get(self, aid):
        return self._atoms[aid]

    def value(self, aid):
        return self._atoms[aid].value

    def ids(self):
        return list(self._atoms)

    def __len__(self):
        return len(self._atoms)

    def replace(self, aid, new_value, reason="repair"):
        a = self._atoms[aid]
        a.history.append((a.version, a.value, reason))
        a.value = new_value
        a.version += 1

    def rollback(self, aid):
        a = self._atoms[aid]
        version, value, _ = a.history.pop()
        a.value, a.version = value, version

    def snapshot(self):
        return {k: a.value for k, a in self._atoms.items()}
