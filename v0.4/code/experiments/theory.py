"""حسابات نظرية تُقارن بالقياس: تقريب Che لنسبة إصابة LRU تحت Zipf، حد لانداور، وحدود الكلفة.

الناتج: v0.4/results/v04_theory.json
"""
import json
import math
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parents[2] / "results" / "v04_theory.json"
KB = 1.380649e-23   # ثابت بولتزمان (J/K)


def che_hit_rate(N, K, s=1.0):
    """تقريب Che et al. (2002): h = Σ p_i (1 − e^{−p_i t_C}) حيث Σ (1 − e^{−p_i t_C}) = K."""
    p = 1 / np.arange(1, N + 1) ** s
    p /= p.sum()
    lo, hi = 0.0, 1e12
    for _ in range(200):
        t = (lo + hi) / 2
        if np.sum(1 - np.exp(-p * t)) < K:
            lo = t
        else:
            hi = t
    return float(np.sum(p * (1 - np.exp(-p * t))))


def landauer(bits, T=300.0):
    return bits * KB * T * math.log(2)


def main():
    cpu = json.loads((OUT.parent / "v04_cpu.json").read_text(encoding="utf-8"))
    n_atoms = cpu["E12"]["per_seed"][0]["curve"][-1]["n"]
    che = {str(k): che_hit_rate(n_atoms, k) for k in (16, 64, 256, 1024)}
    b13 = cpu["E13"]["per_seed"][0]
    bytes_atom = b13["kdna_dict_bytes_per_atom"]
    res = {
        "che_lru_zipf": che,
        "landauer_J_per_bit_300K": landauer(1),
        "landauer_J_per_evicted_atom": landauer(8 * bytes_atom),
        "routing_cost": {str(n): {"flat": n ** 3, "hier_w1": 3 * n, "hier_w2": n + 2 * n + 4 * n}
                         for n in (6, 10, 32, 100)},
        "sha256_collision_bound_1e9_atoms": (1e9) ** 2 / 2 ** 257,
    }
    OUT.write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
