"""ذرات المعادلات: كل علاقة على الصورة lhs^le = coef * prod(var^exp).

العلاقات مصممة بحيث تكون أعمدة مصفوفة الوقوع (ذرة × علاقة) متمايزة،
وهذا هو شرط قابلية تحديد الخطأ المفرد (انظر Proposition 2 في الورقة).
"""
import math

G_TRUE = 9.81
ENTITY_VARS = ["m", "v", "p", "W", "E", "h", "U", "vf"]
GLOBAL_VARS = ["g"]

# id -> (lhs, lhs_exp, coef, {var: exp})
REL_SPECS = {
    "R1": ("p", 1, 1.0, {"m": 1, "v": 1}),
    "R2": ("W", 1, 1.0, {"m": 1, "g": 1}),
    "R3": ("E", 1, 0.5, {"p": 1, "v": 1}),
    "R4": ("E", 1, 0.5, {"m": 1, "v": 2}),
    "R5": ("U", 1, 1.0, {"m": 1, "g": 1, "h": 1}),
    "R6": ("vf", 2, 2.0, {"g": 1, "h": 1}),
}
REL_IDS = list(REL_SPECS)
TOL = 1e-9


def eq_atom_id(rid):
    return f"PHY-MEC-{rid}"


def var_atom_id(entity, var):
    if var in GLOBAL_VARS:
        return "PHY-CON-g"
    return f"FCT-E{entity:05d}-{var}"


def rel_vars(rid):
    lhs, _, _, terms = REL_SPECS[rid]
    return [lhs] + list(terms)


def signatures():
    """توقيع كل متغير = مجموعة العلاقات التي يظهر فيها."""
    sig = {v: set() for v in ENTITY_VARS + GLOBAL_VARS}
    for rid in REL_IDS:
        for v in rel_vars(rid):
            sig[v].add(rid)
    return sig


def evaluate(store, entity, rid):
    """يعيد (نجح؟, البقايا النسبية, الأثر trace)."""
    spec = store.value(eq_atom_id(rid))
    lhs, le, coef, terms = spec["lhs"], spec["le"], spec["coef"], spec["terms"]
    left = store.value(var_atom_id(entity, lhs)) ** le
    right = coef
    for var, ex in terms.items():
        right *= store.value(var_atom_id(entity, var)) ** ex
    resid = abs(left - right) / max(abs(left), 1e-12)
    trace = [eq_atom_id(rid)] + [var_atom_id(entity, v) for v in rel_vars(rid)]
    return resid < TOL, resid, trace


def solve_for(store, entity, rid, var):
    """يحل العلاقة رمزياً لمتغير واحد بافتراض صحة البقية."""
    spec = store.value(eq_atom_id(rid))
    lhs, le, coef, terms = spec["lhs"], spec["le"], spec["coef"], spec["terms"]
    val = lambda x: store.value(var_atom_id(entity, x))
    if var == lhs:
        right = coef
        for x, ex in terms.items():
            right *= val(x) ** ex
        return right ** (1.0 / le)
    rest = coef
    for x, ex in terms.items():
        if x != var:
            rest *= val(x) ** ex
    return (val(lhs) ** le / rest) ** (1.0 / terms[var])


def solve_coef(store, entity, rid):
    spec = store.value(eq_atom_id(rid))
    left = store.value(var_atom_id(entity, spec["lhs"])) ** spec["le"]
    prod = 1.0
    for x, ex in spec["terms"].items():
        prod *= store.value(var_atom_id(entity, x)) ** ex
    return left / prod


def truth(m, v, h, g=G_TRUE):
    return {"m": m, "v": v, "h": h, "p": m * v, "W": m * g,
            "E": 0.5 * m * v * v, "U": m * g * h, "vf": math.sqrt(2 * g * h)}
