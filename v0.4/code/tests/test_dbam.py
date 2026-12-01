"""اختبارات ثوابت DBAM: عدم الفقدان، الميزانية، K-DNA، منع التكرار، التصحيح والتراجع."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dbam import kdna  # noqa: E402
from dbam.active import BudgetExceeded  # noqa: E402
from dbam.address import Address  # noqa: E402
from dbam.knowledge import Knowledge  # noqa: E402
from dbam.memory import STEPS, AtomicMemory, Crash  # noqa: E402


def K(subj="Zorvan", rel="capital", val="Telmira", **kw):
    base = dict(block="geo", cell="countries", stem="capitals")
    base.update(kw)
    return Knowledge(subj, rel, val, **base)


def test_address_roundtrip():
    a = Address(1, 3, 2, 1)
    assert str(a) == "B01.C03.S02.A000001"
    assert Address.parse(str(a)) == a
    with pytest.raises(ValueError):
        Address.parse("B1.C3")


def test_kdna_lossless_and_detects_bitflip():
    k = K(conditions=("year >= 2024",), relations=("B01.C01.S01.A000002",))
    blob = kdna.encode(k)
    assert kdna.decode(blob) == k
    bad = bytearray(blob); bad[-1] ^= 1
    with pytest.raises(kdna.IntegrityError):
        kdna.decode(bytes(bad))


def test_lifecycle_new_then_reactivate(tmp_path):
    m = AtomicMemory(tmp_path, k_max=4)
    out, addr = m.acquire(K())
    assert out == "new" and addr.startswith("B01.C01.S01.A")
    assert m.pool.occupied() == 0          # الحمولة حُذفت من A⁺ بعد الترحيل
    s = m.recall(addr)
    assert s.payload.value == "Telmira" and s.state == "A0*"
    m.release(s); m.pool.drop_recalled()
    assert m.pool.occupied() == 0
    assert m.read(addr).value == "Telmira"  # المرجع في A⁻ باقٍ


def test_dedup_and_conditions_are_identity(tmp_path):
    m = AtomicMemory(tmp_path)
    _, a1 = m.acquire(K())
    out, a2 = m.acquire(K(subj="  ZORVAN "))           # صياغة مختلفة، نفس المعنى
    assert out == "duplicate" and a2 == a1
    out, a3 = m.acquire(K(conditions=("before 1990",), val="Old"))   # شرط مختلف ⇒ معرفة مختلفة
    assert out == "new" and a3 != a1
    out, _ = m.acquire(K(val="Wrong"))                  # تعارض: لا دمج صامت
    assert out == "conflict" and m.index.lookup(a1)["status"] == "red"


def test_correction_and_rollback(tmp_path):
    m = AtomicMemory(tmp_path)
    _, a = m.acquire(K(val="Wrong"))
    out, a2 = m.correct(K(val="Telmira"))
    assert out == "corrected" and a2 == a and m.read(a).value == "Telmira" and m.read(a).version == 2
    m.rollback(a)
    assert m.read(a).value == "Wrong"


def test_active_budget_is_enforced(tmp_path):
    m = AtomicMemory(tmp_path, k_max=3)
    addrs = [m.acquire(K(subj=f"E{i}"))[1] for i in range(50)]
    assert m.pool.peak <= 3
    pinned = [m.recall(a) for a in addrs[:3]]
    with pytest.raises(BudgetExceeded):
        m.recall(addrs[3])
    for s in pinned:
        m.release(s)
    m.recall(addrs[3])                    # بعد التحرير: إسقاط LRU لنسخة غير مثبتة
    assert m.pool.peak <= 3


@pytest.mark.parametrize("step", STEPS[:-1])
def test_no_loss_on_crash_at_every_step(tmp_path, step):
    m = AtomicMemory(tmp_path)
    m.acquire(K(subj="Base"))
    m.crash_at = step
    with pytest.raises(Crash):
        m.acquire(K())
    m2 = AtomicMemory(tmp_path)           # «إعادة تشغيل»: ذاكرة RAM جديدة
    key = AtomicMemory.key_of(K())
    addr = m2.index.find_key(key)
    assert addr is not None and m2.read(addr).value == "Telmira"
    assert len(m2.index) == 2 and not m2.journal.pending()


def test_corruption_marks_red(tmp_path):
    m = AtomicMemory(tmp_path)
    _, a = m.acquire(K())
    e = m.index.lookup(a)
    m.store.corrupt(e["off"], flip_at=e["len"] - 1)
    with pytest.raises(kdna.IntegrityError):
        m.read(a)
    assert m.index.lookup(a)["status"] == "red"


def test_verifier_rejects(tmp_path):
    m = AtomicMemory(tmp_path, verifier=lambda k: k.value != "Bad")
    assert m.acquire(K(val="Bad"))[0] == "rejected"
    assert len(m.index) == 0 and m.pool.occupied() == 0


def test_rollback_without_history_fails(tmp_path):
    m = AtomicMemory(tmp_path)
    _, a = m.acquire(K())
    with pytest.raises(ValueError):
        m.rollback(a)


def test_correction_invalidates_recalled_copy(tmp_path):
    m = AtomicMemory(tmp_path)
    _, a = m.acquire(K(val="Old"))
    s = m.recall(a); m.release(s)
    m.correct(K(val="New"))
    s2 = m.recall(a)
    assert s2.payload.value == "New" and s2.payload.version == 2


def test_hierarchical_router_cost_and_accuracy():
    from dbam import world
    from dbam.routing import FlatRouter, HierarchicalRouter
    facts = world.build(0, 10)
    tr = [(world.QUESTION_TEMPLATES[0].format(r=k.relation, e=k.subject), (k.block, k.cell, k.stem)) for k in facts]
    te = [(world.QUESTION_TEMPLATES[7].format(r=k.relation, e=k.subject), (k.block, k.cell, k.stem)) for k in facts]
    h = HierarchicalRouter().fit(*zip(*tr)); f = FlatRouter().fit(*zip(*tr))
    acc = sum(h.route(q, beam=2)[0][0] == y for q, y in te) / len(te)
    assert acc > 0.95
    assert h.route(te[0][0], beam=1)[1] == 6 + 3 + 2 < f.route(te[0][0])[1] == 36


def test_workspace_follows_links_and_releases(tmp_path):
    from dbam.routing import HierarchicalRouter
    from dbam.workspace import Workspace
    m = AtomicMemory(tmp_path, k_max=8)
    a = Knowledge("Alpha engine", "partner", "Beta engine", block="b", cell="c", stem="s")
    b = Knowledge("Beta engine", "color", "Teal7", block="b", cell="c", stem="s")
    for k in (a, b):
        m.acquire(k)
    r = HierarchicalRouter().fit(["partner of Alpha engine", "color of Beta engine"], [("b", "c", "s")] * 2)
    ws = Workspace(m, r)
    atoms, tau, _ = ws.gather("What is the color of the partner of the Alpha engine?")
    assert {x.value for x in atoms} == {"Beta engine", "Teal7"} and len(tau) == 2
    ws.finish()
    assert m.pool.occupied() == 0
