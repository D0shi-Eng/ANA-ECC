"""بيانات تدريب «القارئ الذري» (E21): عوالم مختلقة منفصلة عن عوالم التقييم.

الفصل الصارم: بذور عوالم 100–107، وإسقاط أي كيان يظهر في عوالم التقييم (1–3)،
وقوالب أسئلة خاصة بالتدريب لا تظهر في التقييم. الهدف دائمًا قيمة من الذرات،
وجزء من الأمثلة معاكس للمعرفة المسبقة (كيانات حقيقية بقيم مختلقة) ليتعلم القارئ تقديم السياق.
"""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(Path(__file__).parent))

from dbam import world  # noqa: E402
from dbam.knowledge import Knowledge  # noqa: E402

TRAIN_TEMPLATES = [
    "What {r} is recorded for the {e}?", "According to the atoms, what is the {r} of the {e}?",
    "Report the {r} of the {e}.", "The {e} has which {r}?", "Look up the {r} of the {e}.",
    "Find the {r} for the {e}.", "Name the {r} of the {e}.", "what's the {r} of the {e}",
]
HOP_TEMPLATES = ["Which {r} does the partner of the {e} have?", "Find the {r} of the {e}'s partner.",
                 "Report the {r} of the partner of the {e}."]
REAL = [("Mount Everest", "height"), ("the Moon", "color"), ("the Nile river", "length"),
        ("Paris", "country"), ("water", "boiling point"), ("the Earth", "number of moons"),
        ("the Sun", "color"), ("Python language", "creator"), ("gold", "chemical symbol"),
        ("the Pacific Ocean", "area"), ("Shakespeare", "nationality"), ("a triangle", "number of sides")]


def line(a):
    return f"- {a.subject} | {a.relation} | {a.value}"


def prompt(q, atoms):
    lines = "\n".join(line(a) for a in atoms)
    return ("Use only these knowledge atoms. Answer with only the value, no explanation.\n"
            f"{lines}\nQuestion: {q}\nAnswer:")


def build(n=6000, seed=0):
    eval_subj = {k.subject for s in (1, 2, 3) for k in world.build(s, 20)}
    facts = [k for s in range(100, 108) for k in world.build(s, 20) if k.subject not in eval_subj]
    rng = random.Random(seed)
    by_e, by_rel = {}, {}
    for k in facts:
        by_e.setdefault(k.subject, []).append(k)
        by_rel.setdefault(k.relation, []).append(k)
    ents = list(by_e)
    out = []
    for i in range(n):
        kind = rng.choices(["atom", "entity", "distract", "hop", "real"], [2, 3, 3, 2, 1])[0]
        if kind == "real":
            s, r = rng.choice(REAL)
            v = world._value(rng)
            atoms = [Knowledge(s, r, v)] + rng.sample(facts, rng.randint(0, 2))
            rng.shuffle(atoms)
            q, ans = rng.choice(TRAIN_TEMPLATES).format(r=r, e=s).replace("the the", "the"), v
        elif kind == "hop":
            a, b = rng.sample(ents, 2)
            tgt = rng.choice(by_e[b])
            link = Knowledge(a, "partner", b)
            atoms = by_e[a] + [link] + by_e[b]
            rng.shuffle(atoms)
            q, ans = rng.choice(HOP_TEMPLATES).format(r=tgt.relation, e=a), tgt.value
        else:
            e = rng.choice(ents)
            tgt = rng.choice(by_e[e])
            if kind == "atom":
                atoms = [tgt]
            elif kind == "entity":
                atoms = list(by_e[e])
            else:
                others = [k for k in rng.sample(by_rel[tgt.relation], 8) if k.subject != e][:6]
                atoms = [tgt] + others + rng.sample(by_e[e], 1)
            rng.shuffle(atoms)
            q, ans = rng.choice(TRAIN_TEMPLATES).format(r=tgt.relation, e=e), tgt.value
        out.append({"kind": kind, "prompt": prompt(q, atoms), "answer": str(ans)})
    return out


if __name__ == "__main__":
    data = build()
    p = ROOT.parent / "results" / "lora_train.jsonl"
    p.write_text("\n".join(json.dumps(d, ensure_ascii=False) for d in data), encoding="utf-8")
    from collections import Counter
    print(len(data), Counter(d["kind"] for d in data))
