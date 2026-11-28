"""خط أساس بارامتري: ذاكرة ترابطية خطية تخزن الحقائق موزعة داخل مصفوفة أوزان.

y = W k ، حيث k مفتاح عشوائي للحقيقة. التعديل من الرتبة الأولى (بروح ROME)
أو مسقطاً على الفضاء الصفري لمفاتيح محمية (بروح AlphaEdit).
"""
import numpy as np


class LinearMemory:
    def __init__(self, keys, values, ridge=1e-3):
        self.K = keys                      # (N, d)
        d = keys.shape[1]
        a = keys.T @ keys + ridge * np.eye(d)
        self.W = np.linalg.solve(a, keys.T @ values).T   # (out, d)

    def recall(self, idx=None):
        k = self.K if idx is None else self.K[idx]
        return k @ self.W.T

    def edit_rank_one(self, i, target):
        k = self.K[i]
        resid = target - self.W @ k
        self.W += np.outer(resid, k) / (k @ k)

    def edit_projected(self, i, target, protected_basis):
        k = self.K[i]
        u = k - protected_basis.T @ (protected_basis @ k) if protected_basis is not None else k
        if u @ k < 1e-10:
            return False                   # لا يوجد اتجاه حر: التعديل مستحيل دون أثر جانبي
        resid = target - self.W @ k
        self.W += np.outer(resid, u) / (u @ k)
        return True


def orthonormal_basis(rows):
    if len(rows) == 0:
        return None
    q, r = np.linalg.qr(rows.T)
    keep = np.abs(np.diag(r)) > 1e-8
    return q[:, keep].T
