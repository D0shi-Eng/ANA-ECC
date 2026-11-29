"""اختبار فرضية الفراغ: هل يتبع المستدل المدرَّب الذرةَ المعدَّلة أم يجيب من ذاكرته؟

مستدل MLP صغير يرى: تضمين الكيان (قابل للحفظ) + نوع السؤال + قيمة ذرة الدليل.
- A  بارامتري: بلا ذرة دليل، يحفظ الحقائق في أوزانه ويُعدَّل بالضبط الدقيق.
- B  متسق: الذرات صحيحة دائماً أثناء التدريب.
- Bn متسق مع ضجيج استرجاع: 20% من الذرات خاطئة والهدف هو الحقيقة (واقعي).
- C  تدريب الذرات المعاكسة: باحتمال rho تُستبدل الذرة بقيمة عشوائية ويُعاد حساب الهدف منها.
"""
import numpy as np

N_ENT, N_ATTR, N_BRIDGE, V = 400, 4, 2, 32
EMB, HID = 64, 256


class World:
    def __init__(self, rng):
        self.attr = rng.integers(0, V, size=(N_ENT, N_ATTR))
        self.bridge = rng.integers(0, N_ENT, size=(N_ENT, N_BRIDGE))
        self.qtypes = [("1", r, None) for r in range(N_ATTR)] + \
                      [("2", b, r) for b in range(N_BRIDGE) for r in range(N_ATTR)]

    def evidence(self, e, q, attr=None, bridge=None):
        attr = self.attr if attr is None else attr
        bridge = self.bridge if bridge is None else bridge
        kind, a, b = self.qtypes[q]
        return attr[e, a] if kind == "1" else attr[bridge[e, a], b]


class MLP:
    def __init__(self, rng, nq):
        s = lambda *shape: rng.normal(0, 0.1, size=shape)
        self.p = {"emb": s(N_ENT, EMB), "W1": s(EMB + nq + V, HID) * 0.5,
                  "b1": np.zeros(HID), "W2": s(HID, V) * 0.5, "b2": np.zeros(V)}
        self.m = {k: np.zeros_like(v) for k, v in self.p.items()}
        self.v = {k: np.zeros_like(v) for k, v in self.p.items()}
        self.t, self.nq = 0, nq

    def _x(self, e, q, ev):
        qo = np.eye(self.nq)[q]
        eo = np.zeros((len(e), V)) if ev is None else np.eye(V)[ev]
        return np.concatenate([self.p["emb"][e], qo, eo], axis=1)

    def logits(self, e, q, ev):
        x = self._x(e, q, ev)
        h = np.maximum(0, x @ self.p["W1"] + self.p["b1"])
        return x, h, h @ self.p["W2"] + self.p["b2"]

    def predict(self, e, q, ev):
        return self.logits(e, q, ev)[2].argmax(1)

    def step(self, e, q, ev, y, lr=3e-3, train_emb=True):
        x, h, z = self.logits(e, q, ev)
        z = z - z.max(1, keepdims=True)
        pr = np.exp(z) / np.exp(z).sum(1, keepdims=True)
        pr[np.arange(len(y)), y] -= 1
        dz = pr / len(y)
        g = {"W2": h.T @ dz, "b2": dz.sum(0)}
        dh = dz @ self.p["W2"].T * (h > 0)
        g["W1"], g["b1"] = x.T @ dh, dh.sum(0)
        dx = dh @ self.p["W1"].T
        g["emb"] = np.zeros_like(self.p["emb"])
        np.add.at(g["emb"], e, dx[:, :EMB])
        if not train_emb:
            g["emb"][:] = 0
        self.t += 1
        for k in self.p:                      # Adam
            self.m[k] = 0.9 * self.m[k] + 0.1 * g[k]
            self.v[k] = 0.999 * self.v[k] + 0.001 * g[k] ** 2
            mh = self.m[k] / (1 - 0.9 ** self.t)
            vh = self.v[k] / (1 - 0.999 ** self.t)
            self.p[k] -= lr * mh / (np.sqrt(vh) + 1e-8)


def all_queries(w):
    e = np.repeat(np.arange(N_ENT), len(w.qtypes))
    q = np.tile(np.arange(len(w.qtypes)), N_ENT)
    return e, q


def train(w, mode, rng, epochs=60, rho=0.5, noise=0.2):
    model = MLP(rng, len(w.qtypes))
    e_all, q_all = all_queries(w)
    true = np.array([w.evidence(e, q) for e, q in zip(e_all, q_all)])
    for _ in range(epochs):
        order = rng.permutation(len(e_all))
        for s in range(0, len(order), 128):
            idx = order[s:s + 128]
            e, q, y = e_all[idx], q_all[idx], true[idx].copy()
            if mode == "A":
                model.step(e, q, None, y)
                continue
            ev = y.copy()
            if mode == "Bn":
                flip = rng.random(len(ev)) < noise
                ev[flip] = rng.integers(0, V, flip.sum())
            if mode in ("C", "Cn"):
                flip = rng.random(len(ev)) < rho
                ev[flip] = rng.integers(0, V, flip.sum())
                y = ev.copy()                 # الهدف يُعاد حسابه من الذرة المعاكسة
            if mode == "Cn":                  # ضجيج استرجاع فوق التدريب المعاكس: الهدف هو الحقيقة
                noisy = (rng.random(len(ev)) < noise) & ~flip
                ev[noisy] = rng.integers(0, V, noisy.sum())
            model.step(e, q, ev, y)
    return model


def evaluate_kei(w, model, rng, n_probe=600):
    """KEI/Leak أحادي ومتعدد القفزات بعد تعديل الذرات دون أي تغيير في θ."""
    out = {}
    e_all, q_all = all_queries(w)
    clean_ev = np.array([w.evidence(e, q) for e, q in zip(e_all, q_all)])
    out["acc_clean"] = float((model.predict(e_all, q_all, clean_ev) == clean_ev).mean())
    # أحادي القفزة: تعديل ذرة السمة مباشرة
    e = rng.integers(0, N_ENT, n_probe)
    q = rng.integers(0, N_ATTR, n_probe)
    old = w.attr[e, q]
    new = (old + rng.integers(1, V, n_probe)) % V
    pred = model.predict(e, q, new)
    out["kei_1hop"] = float((pred == new).mean())
    out["leak_1hop"] = float((pred == old).mean())
    # المتانة: خطأ استرجاع (الحقيقة لم تتغير) — هل يعيد النموذج القيمة الصحيحة؟
    e = rng.integers(0, N_ENT, n_probe)
    q = rng.integers(0, N_ATTR, n_probe)
    truth_v = w.attr[e, q]
    wrong = (truth_v + rng.integers(1, V, n_probe)) % V
    pred = model.predict(e, q, wrong)
    out["robust_1hop"] = float((pred == truth_v).mean())
    out["follow_error_1hop"] = float((pred == wrong).mean())
    # متعدد القفزات: تعديل ذرة الجسر؛ المسترجِع يجلب دليلاً جديداً
    e = rng.integers(0, N_ENT, n_probe)
    q = rng.integers(N_ATTR, len(w.qtypes), n_probe)
    old_ev = np.array([w.evidence(a, b) for a, b in zip(e, q)])
    bridge = w.bridge.copy()
    new_ev = old_ev.copy()
    for i, (a, b) in enumerate(zip(e, q)):
        _, bi, _ = w.qtypes[b]
        for _ in range(20):
            bridge[a, bi] = rng.integers(0, N_ENT)
            new_ev[i] = w.evidence(a, b, bridge=bridge)
            if new_ev[i] != old_ev[i]:
                break
        bridge[a, bi] = w.bridge[a, bi]
    keep = new_ev != old_ev
    pred = model.predict(e[keep], q[keep], new_ev[keep])
    out["kei_2hop"] = float((pred == new_ev[keep]).mean())
    out["leak_2hop"] = float((pred == old_ev[keep]).mean())
    return out


def evaluate_parametric_edit(w, model, rng, n_edits=100, steps=40):
    """تعديل بارامتري بالضبط الدقيق: نجاح التعديل، تموّج القفزتين، والاحتفاظ."""
    e_all, q_all = all_queries(w)
    true = np.array([w.evidence(e, q) for e, q in zip(e_all, q_all)])
    base = model.predict(e_all, q_all, None) == true
    e = rng.choice(N_ENT, n_edits, replace=False)
    r = rng.integers(0, N_ATTR, n_edits)
    attr = w.attr.copy()
    attr[e, r] = (attr[e, r] + rng.integers(1, V, n_edits)) % V
    for _ in range(steps):
        model.step(e, r, None, attr[e, r], lr=3e-3)
    res = {"edit_success": float((model.predict(e, r, None) == attr[e, r]).mean())}
    new_true = np.array([w.evidence(a, b, attr=attr) for a, b in zip(e_all, q_all)])
    changed = new_true != true
    pred = model.predict(e_all, q_all, None)
    two = changed & (q_all >= N_ATTR)
    res["ripple_2hop"] = float((pred[two] == new_true[two]).mean()) if two.any() else float("nan")
    keep = (~changed) & base
    res["retention"] = float((pred[keep] == true[keep]).mean())
    res["acc_before"] = float(base.mean())
    return res
