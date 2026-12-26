"""Search for a counterexample in the open strip of Theorem 3: seven candidates, k = 5.

The law holds there if every cell C of S_7 satisfies |sum P|^2/|C| - (m-k+1-1/(k-1))|C| <= k!/(k-1) = 30.
Annealing over cells that add or remove one placement at a time. A search is evidence, not a proof.
"""
from itertools import permutations
from math import factorial
from pathlib import Path
import json, time
import numpy as np

M, K, SEED, STARTS = 7, 5, 700005, 60
SLOPE, LIMIT = M-K+1-1/(K-1), factorial(K)/(K-1)


def main():
    t0, rng = time.perf_counter(), np.random.default_rng(SEED)
    P = np.array(list(permutations(range(M))))
    X = np.zeros((len(P), M*M))
    X[np.arange(len(P))[:, None], np.arange(M)*M+P] = 1
    best, sizes, reached = -np.inf, {}, 0
    for start in range(STARTS):
        size = int(rng.integers(20, 125))
        if start % 3 == 0:                                        # a random cell
            inside = np.zeros(len(P), bool)
            inside[rng.choice(len(P), size, False)] = True
        elif start % 3 == 1:                                      # a damaged coset of S_5
            inside = (P[:, 0] == 0) & (P[:, 1] == 1) & (rng.random(len(P)) < .9)
        else:                                                     # a cap in a random direction
            score = X@rng.normal(size=M*M)
            inside = score >= np.sort(score)[-size]
        total, n, heat, top = X[inside].sum(0), int(inside.sum()), 3., -np.inf
        for _ in range(1500):
            inner, square = X@total, total@total
            add = (square+2*inner+M)/(n+1)-SLOPE*(n+1)
            drop = (square-2*inner+M)/max(n-1, 1)-SLOPE*(n-1) if n > 2 else np.full(len(P), -1e9)
            value = np.where(inside, drop, add)
            heat = max(heat*.995, 1e-3)
            j = int((value+.5*heat*rng.gumbel(size=len(P))).argmax())
            total, n, inside[j] = total+(-1 if inside[j] else 1)*X[j], n+(-1 if inside[j] else 1), not inside[j]
            if 24 <= n <= 120 and value[j] > top:
                top, arg = float(value[j]), n
        reached += top > LIMIT-1e-9
        sizes[str(arg)] = sizes.get(str(arg), 0)+1
        best = max(best, top)
    assert best <= LIMIT+1e-9, best
    out = dict(candidates=M, k=K, limit=LIMIT, starts=STARTS, largest=round(best, 9), starts_that_reach_it=reached,
               size_of_best_cell=sizes, seconds=round(time.perf_counter()-t0, 2))
    path = Path(__file__).resolve().parent/'resultados'
    path.mkdir(exist_ok=True)
    (path/'i_tramo_abierto.json').write_text(json.dumps(out, indent=1)+'\n')
    print('i_tramo_abierto PASS', out)


if __name__ == '__main__':
    main()
