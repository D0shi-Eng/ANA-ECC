"""عالم معرفي اصطناعي هرمي (بلوك/خلية/خلية جذعية) بكيانات مُختلَقة لا يعرفها أي نموذج مسبقًا.

الكيانات والقيم مختلقة عمدًا: أي إجابة صحيحة لا يمكن أن تأتي من أوزان النموذج،
بل من الذرات المسترجعة فقط — وهذا شرط عدالة القياس.
"""
import random

from .knowledge import Knowledge

# بلوك -> خلية -> خلية جذعية -> (اسم نوع الكيان، علاقات)
TAXONOMY = {
    "mathematics": {
        "algebra": {"groups": ("finite group", ["order", "generator", "discoverer"]),
                    "polynomials": ("named polynomial", ["degree", "leading coefficient", "root count"])},
        "numbers": {"arithmetic": ("arithmetic rule", ["operator", "identity element", "inverse rule"]),
                    "sequences": ("integer sequence", ["first term", "growth rate", "index name"])},
        "statistics": {"distributions": ("probability distribution", ["mean", "variance", "support"]),
                       "estimators": ("statistical estimator", ["bias", "efficiency", "sample size"])},
    },
    "physics": {
        "mechanics": {"orbits": ("orbital body", ["period", "eccentricity", "host star"]),
                      "materials": ("alloy", ["density", "melting point", "tensile strength"])},
        "electromagnetism": {"circuits": ("circuit element", ["resistance", "rated voltage", "inventor"]),
                             "waves": ("waveguide", ["cutoff frequency", "mode", "impedance"])},
        "thermodynamics": {"engines": ("heat engine", ["efficiency", "working fluid", "cycle"]),
                           "phases": ("phase transition", ["critical temperature", "latent heat", "order"])},
    },
    "chemistry": {
        "organic": {"compounds": ("organic compound", ["formula", "boiling point", "functional group"]),
                    "reactions": ("named reaction", ["catalyst", "yield", "solvent"])},
        "inorganic": {"minerals": ("mineral", ["crystal system", "hardness", "color"]),
                      "complexes": ("metal complex", ["central metal", "ligand", "geometry"])},
        "biochemistry": {"enzymes": ("enzyme", ["substrate", "optimal pH", "cofactor"]),
                         "pathways": ("metabolic pathway", ["first enzyme", "end product", "location"])},
    },
    "programming": {
        "languages": {"compilers": ("compiler", ["target", "author", "release year"]),
                      "libraries": ("software library", ["license", "maintainer", "language"])},
        "algorithms": {"sorting": ("sorting algorithm", ["time complexity", "stability", "designer"]),
                       "graphs": ("graph algorithm", ["space complexity", "input type", "designer"])},
        "systems": {"kernels": ("kernel module", ["scheduler", "syscall count", "maintainer"]),
                    "databases": ("database engine", ["storage format", "query language", "isolation level"])},
    },
    "security": {
        "cryptography": {"ciphers": ("block cipher", ["key size", "block size", "round count"]),
                         "hashes": ("hash function", ["digest size", "designer", "construction"])},
        "threats": {"malware": ("malware family", ["first seen", "vector", "target platform"]),
                    "vulnerabilities": ("vulnerability", ["severity", "affected component", "patch version"])},
        "access": {"protocols": ("authentication protocol", ["token type", "port", "standard body"]),
                   "policies": ("access policy", ["scope", "owner", "review period"])},
    },
    "economics": {
        "markets": {"currencies": ("currency", ["issuer", "symbol", "peg"]),
                    "exchanges": ("stock exchange", ["founding year", "index", "city"])},
        "finance": {"instruments": ("financial instrument", ["maturity", "coupon", "rating"]),
                    "firms": ("holding firm", ["founder", "headquarters", "sector"])},
        "policy": {"taxes": ("tax scheme", ["rate", "base", "authority"]),
                   "trade": ("trade agreement", ["signatories", "tariff level", "signing year"])},
    },
}

_SYL = ["ka", "lo", "ve", "mi", "zor", "tal", "nex", "ru", "qui", "sha", "dra", "bel", "tor", "vin",
        "pha", "lum", "gor", "sel", "ixi", "mar", "oda", "fen", "cry", "wal", "zen", "pul", "yth"]


def _name(rng, used, n=3):
    while True:
        s = "".join(rng.choice(_SYL) for _ in range(n)).capitalize()
        if s not in used:
            used.add(s)
            return s


def _value(rng):
    """قيمة مختلقة (لا يلزم تفردها)."""
    return "".join(rng.choice(_SYL) for _ in range(2)).capitalize() + str(rng.randint(2, 98))


def stems():
    return [(b, c, s) for b in TAXONOMY for c in TAXONOMY[b] for s in TAXONOMY[b][c]]


def build(seed=0, entities_per_stem=20):
    """يعيد قائمة Knowledge مع حقيقة قاعدية لكل (كيان، علاقة)."""
    rng = random.Random(seed)
    used, facts = set(), []
    n_syl = 3 if entities_per_stem <= 200 else 4
    for b, c, s in stems():
        noun, rels = TAXONOMY[b][c][s]
        for _ in range(entities_per_stem):
            ent = f"{_name(rng, used, n_syl)} {noun}"
            for r in rels:
                facts.append(Knowledge(ent, r, _value(rng), block=b, cell=c, stem=s,
                                       source="world"))
    return facts


QUESTION_TEMPLATES = [
    "What is the {r} of the {e}?", "Tell me the {r} of the {e}.", "For the {e}, what is its {r}?",
    "I need the {r} of the {e}.", "Which {r} does the {e} have?", "State the {r} for the {e}.",
    "Do you know the {r} of the {e}?", "Give the {r} associated with the {e}.",
]


def question(k: Knowledge, rng) -> str:
    return rng.choice(QUESTION_TEMPLATES).format(r=k.relation, e=k.subject)
