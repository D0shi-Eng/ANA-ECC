"""النواة الإدراكية (منفّذ رمزي) + حلقة التحقق الاستدلالية.

المهمة تُحل بمسار أساسي واحد؛ والحلقة تفحص كل علاقة تشترك مع أثر المهمة
في ذرة واحدة على الأقل، فإن فشلت إحداها تمتنع النواة عن الإجابة.
"""
from .relations import REL_IDS, REL_SPECS, eq_atom_id, evaluate, var_atom_id

TASKS = {"KE": "R4", "MOM": "R1", "WEIGHT": "R2", "PE": "R5", "FALL": "R6"}


def task_trace(entity, task):
    rid = TASKS[task]
    _, _, _, terms = REL_SPECS[rid]
    return [eq_atom_id(rid)] + [var_atom_id(entity, v) for v in terms]


def compute(store, entity, task):
    rid = TASKS[task]
    spec = store.value(eq_atom_id(rid))
    out = spec["coef"]
    for var, ex in spec["terms"].items():
        out *= store.value(var_atom_id(entity, var)) ** ex
    return out ** (1.0 / spec["le"])


def answer(store, entity, task, ring=True):
    """يعيد (الإجابة أو None عند الامتناع, الأثر, عدد عمليات التحقق)."""
    trace = task_trace(entity, task)
    y = compute(store, entity, task)
    if not ring:
        return y, trace, 0
    tset, checks = set(trace), 0
    for rid in REL_IDS:
        ok, _, rtrace = evaluate(store, entity, rid)
        if tset & set(rtrace):
            checks += 1
            if not ok:
                return None, trace, checks
    return y, trace, checks


def is_correct(y, y_true, tol=1e-6):
    return y is not None and abs(y - y_true) <= tol * max(abs(y_true), 1e-12)
