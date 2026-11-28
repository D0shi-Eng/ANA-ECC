"""موجّه البلوكات: انحدار لوجستي متعدد الفئات على n-grams حرفية مُجزّأة (hashing).

الاختبار على قوالب صياغة لم تظهر في التدريب لقياس التعميم لا الحفظ.
"""
import zlib

import numpy as np

BLOCKS = ["physics", "mathematics", "programming", "logic"]
FILL = {
    "physics": ["a 3 kg cart", "a falling stone", "a pendulum", "an electron", "a satellite",
                "a spring", "a rocket", "a charged sphere"],
    "mathematics": ["the integral of x squared", "a 4x4 matrix", "the prime 97", "a quadratic",
                    "the series 1/n^2", "a triangle", "the derivative of sin x", "a polynomial"],
    "programming": ["a Python list", "a binary tree", "a SQL query", "a race condition",
                    "a REST endpoint", "a hash map", "a recursive function", "a memory leak"],
    "logic": ["all men are mortal", "p implies q", "a syllogism", "modus tollens",
              "a contradiction", "a truth table", "de Morgan's law", "an invalid argument"],
}
TEMPLATES = {
    "physics": ["what force acts on {x}", "compute the energy of {x}", "how fast does {x} move",
                "find the momentum of {x}", "what is the acceleration of {x}",
                "estimate the work done on {x}", "simulate the motion of {x}",
                "what is the potential energy of {x}", "how much heat does {x} lose",
                "what field surrounds {x}"],
    "mathematics": ["solve {x}", "prove a property of {x}", "simplify {x}", "evaluate {x}",
                    "find the eigenvalues of {x}", "factor {x}", "is {x} convergent",
                    "compute the area of {x}", "differentiate {x}", "find the roots of {x}"],
    "programming": ["debug {x}", "write code for {x}", "optimize {x}", "refactor {x}",
                    "write unit tests for {x}", "explain the complexity of {x}",
                    "fix the bug in {x}", "implement {x} in Rust", "profile {x}",
                    "review {x} for security"],
    "logic": ["is it valid that {x}", "derive a conclusion from {x}", "formalize {x}",
              "check the consistency of {x}", "what follows from {x}", "negate {x}",
              "translate {x} into predicate logic", "find the fallacy in {x}",
              "is {x} a tautology", "give a counterexample to {x}"],
}
DIM = 4096


def featurize(text):
    t = f"  {text.lower()}  "
    v = np.zeros(DIM)
    for n in (3, 4):
        for i in range(len(t) - n + 1):
            v[zlib.crc32(t[i:i + n].encode()) % DIM] += 1.0
    for w in text.lower().split():
        v[zlib.crc32(("w:" + w).encode()) % DIM] += 1.0
    return v / (np.linalg.norm(v) + 1e-9)


def dataset(rng, n_train_templates=6):
    train, test = [], []
    for bi, b in enumerate(BLOCKS):
        tmpl = list(TEMPLATES[b])
        rng.shuffle(tmpl)
        for k, t in enumerate(tmpl):
            for x in FILL[b]:
                (train if k < n_train_templates else test).append((t.format(x=x), bi))
    return train, test


def train_eval(seed):
    rng = np.random.default_rng(seed)
    import random
    tr, te = dataset(random.Random(seed))
    X = np.array([featurize(s) for s, _ in tr]); y = np.array([b for _, b in tr])
    Xt = np.array([featurize(s) for s, _ in te]); yt = np.array([b for _, b in te])
    W = np.zeros((DIM, len(BLOCKS)))
    for _ in range(300):
        z = X @ W
        z -= z.max(1, keepdims=True)
        p = np.exp(z); p /= p.sum(1, keepdims=True)
        p[np.arange(len(y)), y] -= 1
        W -= 2.0 * (X.T @ p / len(y) + 1e-4 * W)
    zt = Xt @ W
    top1 = float((zt.argmax(1) == yt).mean())
    top2 = float(np.mean([yt[i] in np.argsort(-zt[i])[:2] for i in range(len(yt))]))
    return {"top1": top1, "top2": top2, "n_test": int(len(yt)), "n_train": int(len(y))}
