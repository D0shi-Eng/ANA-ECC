"""الجراحة الذرية كمعاملة: اقتراح ← تطبيق في الموضع ← اختبار ← اعتماد أو تراجع."""
import copy
import statistics

from .relations import (REL_IDS, evaluate, rel_vars, solve_coef, solve_for,
                        var_atom_id)


def _entity_ok(store, e):
    return all(evaluate(store, e, r)[0] for r in REL_IDS)


def _propose_local(store, e, var, suspect_vars):
    for rid in REL_IDS:
        vs = rel_vars(rid)
        if var in vs and not (set(vs) - {var}) & suspect_vars:
            return solve_for(store, e, rid, var)
    return None


def repair_entity(store, e, candidates, stats):
    """يجرب التفسيرات الدنيا بالترتيب؛ يعتمد أول تفسير يجعل كل علاقات الكيان صحيحة."""
    for cand in candidates:
        vars_ = [aid.rsplit("-", 1)[1] for aid in cand]
        applied = []
        for var in vars_:
            new = _propose_local(store, e, var, set(vars_) - {var})
            if new is None:
                break
            store.replace(var_atom_id(e, var), new, "repair")
            applied.append(var_atom_id(e, var))
        if len(applied) == len(vars_) and _entity_ok(store, e):
            stats["committed"] += 1
            return applied
        for aid in reversed(applied):
            store.rollback(aid)
        stats["rolled_back"] += 1
    return []


def repair_global(store, aid, clean_entities, stats):
    """إصلاح ذرة مشتركة بتقدير وسيط عبر كيانات سليمة، ثم اختبار انحدار شامل."""
    before = sum(_entity_ok(store, e) for e in clean_entities)
    if aid == "PHY-CON-g":
        new = statistics.median(solve_for(store, e, "R2", "g") for e in clean_entities)
    else:
        rid = aid.rsplit("-", 1)[1]
        spec = copy.deepcopy(store.value(aid))
        spec["coef"] = statistics.median(solve_coef(store, e, rid) for e in clean_entities)
        new = spec
    store.replace(aid, new, "repair")
    after = sum(_entity_ok(store, e) for e in clean_entities)
    if after > before:
        stats["committed"] += 1
        return True
    store.rollback(aid)
    stats["rolled_back"] += 1
    return False
