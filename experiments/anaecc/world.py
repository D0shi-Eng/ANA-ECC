"""توليد عالم فيزيائي اصطناعي وبناء مخزن الذرات منه."""
import copy
import random

from .atoms import Atom, AtomStore
from .relations import (ENTITY_VARS, G_TRUE, REL_SPECS, eq_atom_id,
                        truth, var_atom_id)


def build_world(n_entities, seed):
    rng = random.Random(seed)
    store = AtomStore()
    store.add(Atom("PHY-CON-g", "constant", "physics", "mechanics", G_TRUE))
    for rid, (lhs, le, coef, terms) in REL_SPECS.items():
        store.add(Atom(eq_atom_id(rid), "equation", "physics", "mechanics",
                       {"lhs": lhs, "le": le, "coef": coef, "terms": dict(terms)}))
    for e in range(n_entities):
        t = truth(rng.uniform(0.5, 50), rng.uniform(0.5, 30), rng.uniform(1, 100))
        for var in ENTITY_VARS:
            store.add(Atom(var_atom_id(e, var), "fact", "physics", "objects", t[var]))
    return store, store.snapshot()


def perturb_factor(rng):
    """عامل إفساد مضاعف بين 5% و 170% في أي اتجاه."""
    f = 1.0 + rng.uniform(0.05, 1.7)
    return f if rng.random() < 0.5 else 1.0 / f


def inject_entity_faults(store, n_entities, n_faults, rng):
    targets = rng.sample([(e, v) for e in range(n_entities) for v in ENTITY_VARS], n_faults)
    faulty = set()
    for e, v in targets:
        aid = var_atom_id(e, v)
        store.replace(aid, store.value(aid) * perturb_factor(rng), "fault")
        faulty.add(aid)
    return faulty


def inject_global_fault(store, aid, rng):
    if aid == "PHY-CON-g":
        store.replace(aid, store.value(aid) * perturb_factor(rng), "fault")
    else:
        spec = copy.deepcopy(store.value(aid))
        spec["coef"] *= perturb_factor(rng)
        store.replace(aid, spec, "fault")
    return {aid}
