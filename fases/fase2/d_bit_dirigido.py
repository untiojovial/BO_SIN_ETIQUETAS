"""Theorem D without the balance hypothesis.

For the swap contrast the energy of a one-bit rule only depends on the set A of ordered slot
pairs (slot of i, slot of j) that send a 1. With k = |A|, M = m(m-1) and s = outdegree minus
indegree, energy = a^2 |s|^2/(k(M-k)). Balanced rules have k = M/2.

Reduction. Energy is convex in the channel, so deterministic rules suffice, and k <= M/2 by
exchanging the two messages. For fixed k an optimal A collects the k largest v_p - v_q with
v = s/|s|; breaking ties by the order of v it is a staircase: if (p,q) is in A with p before
q, so is every (p',q') with p' <= p and q' >= q. There are Catalan(m) staircases.

The script enumerates them exactly for m <= 12, and every one of the 2^(m(m-1)) rules for
m = 3, 4. No proof for general m is claimed. An attempted proof that bounds |s_B|^2 for the
omitted pairs B by twice their total gap fails: it would need c^2+cn-c-3n-2 <= 0 with
n = m-1-c, which is false from c = 3. The half-split rule "i in the first half and j in the
second" has energy 4a^2/(3m-4), so its ratio to the relative-order bit tends to one.
"""
import itertools, math, time
from fractions import Fraction as Q
import numpy as np
from comun import save


def best_balanced(m):
    return Q(4*(m+1), 3*m*(m-1))           # for a = 1


def every_bit(m):
    pairs = list(itertools.permutations(range(m), 2))
    M = len(pairs)
    best = Q(0)
    B = np.zeros((M, m), int)
    for r, (p, q) in enumerate(pairs):
        B[r, p], B[r, q] = 1, -1
    half = M//2
    low = ((np.arange(2**half)[:, None] >> np.arange(half)) & 1)
    s_low, k_low = low@B[:half], low.sum(1)
    count = 0
    for h in range(2**(M-half)):
        bits = (h >> np.arange(M-half)) & 1
        s, k = s_low+bits@B[half:], k_low+bits.sum()
        ok = (k > 0) & (k < M)
        count += int(ok.sum())
        num, den = (s*s).sum(1)[ok], (k*(M-k))[ok]
        i = np.argmax(num/den)
        best = max(best, Q(int(num[i]), int(den[i])))
    assert best == best_balanced(m)
    return dict(m=m, rules=count, best=str(best))


def staircases(m):
    """reach[p] = first q with (p,q) in A. Nondecreasing sequences with reach[p] > p."""
    best, count, unbalanced = Q(0), 0, Q(0)
    M = m*(m-1)

    def visit(p, reach):
        nonlocal best, count, unbalanced
        if p == m:
            count += 1
            k = sum(m-r for r in reach)
            if k == 0:
                return
            s = [m-reach[i]-sum(reach[j] <= i for j in range(i)) for i in range(m)]
            e = Q(sum(v*v for v in s), k*(M-k))
            best = max(best, e)
            if 2*k < M:
                unbalanced = max(unbalanced, e)
            return
        for r in range(max(p+1, reach[-1] if reach else 0), m+1):
            visit(p+1, reach+[r])
    visit(0, [])
    assert count == math.comb(2*m, m)//(m+1) and best == best_balanced(m)
    return dict(m=m, staircases=count, best=str(best), best_unbalanced=str(unbalanced),
                ratio=float(unbalanced/best))


def half_split(m):
    """Exact ratio of the unbalanced half-split rule to the relative-order bit, m even."""
    return Q(4, 3*m-4)/best_balanced(m)


def main():
    t0 = time.perf_counter()
    out = dict(all_bits=[every_bit(m) for m in (3, 4)], staircases=[staircases(m) for m in range(3, 13)],
               half_split_ratio={m: float(half_split(m)) for m in (4, 8, 16, 64, 256)})
    save('d_bit_dirigido', out, t0)


if __name__ == '__main__':
    main()
