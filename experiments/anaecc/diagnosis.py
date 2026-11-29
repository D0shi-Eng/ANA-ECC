"""التشخيص السببي بفك المتلازمة (syndrome decoding) على مصفوفة الوقوع ذرة×علاقة.

الفكرة: العلاقات الزائدة بين الذرات تعمل كرموز تكافؤ (parity checks).
مجموعة العلاقات الفاشلة لكيان ما = متلازمة؛ ونبحث عن أصغر مجموعة ذرات
يساوي اتحاد تواقيعها المتلازمةَ تماماً (مبدأ الاقتصاد).
"""
from itertools import combinations

from .relations import (ENTITY_VARS, REL_IDS, eq_atom_id, evaluate,
                        signatures, var_atom_id)

SIG = signatures()
GLOBAL_SIG = {"PHY-CON-g": SIG["g"], **{eq_atom_id(r): {r} for r in REL_IDS}}


def syndromes(store, n_entities, rels=None):
    rels = REL_IDS if rels is None else rels
    out = {}
    for e in range(n_entities):
        failed = {r for r in rels if not evaluate(store, e, r)[0]}
        if failed:
            out[e] = failed
    return out


def _minimal_covers(target, sig_map, max_size=2):
    keys = list(sig_map)
    for size in range(1, max_size + 1):
        hits = [c for c in combinations(keys, size)
                if set().union(*(sig_map[k] for k in c)) == target]
        if hits:
            return hits
    return []


def restricted_signatures(rels):
    """تواقيع الذرات (أعمدة H) حين لا تتوفر إلا العلاقات rels."""
    keep = set(rels)
    return {v: s & keep for v, s in SIG.items()}


def diagnose(store, n_entities, global_threshold=0.9, rels=None):
    """يعيد: (الذرات العالمية المشتبه بها, {كيان: قائمة التفسيرات الدنيا}).

    rels: مجموعة فرعية من العلاقات المتاحة للمفكك (الافتراضي: كلها).
    """
    rels = REL_IDS if rels is None else list(rels)
    sig = restricted_signatures(rels)
    syn = syndromes(store, n_entities, rels)
    rate = {r: sum(r in s for s in syn.values()) / n_entities for r in rels}
    global_rels = {r for r, x in rate.items() if x > global_threshold}
    global_suspects = []
    if global_rels:
        gsig = {k: v & set(rels) for k, v in GLOBAL_SIG.items()}
        covers = _minimal_covers(global_rels, {k: v for k, v in gsig.items() if v}, max_size=3)
        global_suspects = list(covers[0]) if len(covers) == 1 else \
            sorted(set().union(*covers)) if covers else []
    local = {}
    ent_sig = {v: sig[v] - global_rels for v in ENTITY_VARS}
    ent_sig = {v: s for v, s in ent_sig.items() if s}
    for e, s in syn.items():
        s = s - global_rels
        if not s:
            continue
        covers = _minimal_covers(s, ent_sig)
        local[e] = [tuple(var_atom_id(e, v) for v in c) for c in covers]
    return global_suspects, local


def participation_blame(store, n_entities):
    """خط أساس: اتهام كل ذرة شاركت في علاقة فاشلة (مشاركة لا سببية)."""
    blamed = set()
    for e, s in syndromes(store, n_entities).items():
        for r in s:
            blamed.update(evaluate(store, e, r)[2])
    return blamed
