"""التوجيه الدلالي الهرمي: بلوك ← خلية ← خلية جذعية، مقابل توجيه مسطح على كل الخلايا الجذعية.

كلفة الهرمي بعدد المقارنات = B + C + S (مع حزمة عرضها w: B + w·C + w²·S تقريبًا)،
وكلفة المسطح = B·C·S. المصنف في كل مستوى: أقرب مركز بجيب التمام على سمات n-gram مُجزّأة.
"""
import zlib

import numpy as np

DIM = 2048


def featurize(text: str) -> np.ndarray:
    t = f"  {text.lower()}  "
    v = np.zeros(DIM, dtype=np.float32)
    for n in (3, 4):
        for i in range(len(t) - n + 1):
            v[zlib.crc32(t[i:i + n].encode()) % DIM] += 1.0
    for w in text.lower().split():
        v[zlib.crc32(("w:" + w).encode()) % DIM] += 2.0
    return v / (np.linalg.norm(v) + 1e-9)


def _centroids(X, labels):
    keys = sorted(set(labels))
    lab = np.array([keys.index(l) for l in labels])
    C = np.stack([X[lab == i].mean(0) for i in range(len(keys))])
    C /= np.linalg.norm(C, axis=1, keepdims=True) + 1e-9
    return keys, C


class FlatRouter:
    def fit(self, texts, stems):
        self.keys, self.C = _centroids(np.stack([featurize(t) for t in texts]), stems)
        return self

    def route(self, text, top=1):
        s = self.C @ featurize(text)
        idx = np.argsort(-s)[:top]
        return [self.keys[i] for i in idx], len(self.keys)


class HierarchicalRouter:
    def fit(self, texts, stems):
        X = np.stack([featurize(t) for t in texts])
        self.root = _centroids(X, [s[0] for s in stems])
        self.cells, self.stems = {}, {}
        for b in self.root[0]:
            m = [i for i, s in enumerate(stems) if s[0] == b]
            self.cells[b] = _centroids(X[m], [stems[i][:2] for i in m])
            for c in self.cells[b][0]:
                mm = [i for i in m if stems[i][:2] == c]
                self.stems[c] = _centroids(X[mm], [stems[i] for i in mm])
        return self

    @staticmethod
    def _top(level, x, w):
        keys, C = level
        s = C @ x
        return [(keys[i], float(s[i])) for i in np.argsort(-s)[:w]], len(keys)

    def route(self, text, top=1, beam=1):
        x = featurize(text)
        cost = 0
        blocks, n = self._top(self.root, x, beam); cost += n
        cand = []
        for b, sb in blocks:
            cells, n = self._top(self.cells[b], x, beam); cost += n
            for c, sc in cells:
                stems, n = self._top(self.stems[c], x, top); cost += n
                cand += [(st, sb + sc + ss) for st, ss in stems]
        cand.sort(key=lambda t: -t[1])
        return [c for c, _ in cand[:top]], cost
