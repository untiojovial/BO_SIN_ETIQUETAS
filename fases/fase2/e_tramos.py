"""Theorem E by a different route: set partitions, characters of S_m and local search.

Notation. F = m!. fix(g) is the number of fixed points of g, so <P,Q> = fix(P^-1 Q) for
permutation matrices. For a cell C put E(C) = |sum_{P in C} P|^2/|C|. The trace of a
deterministic recorder with cells C is T = (1/F) sum_C E(C) - 1.

Certificate for a slope index k in 2..m. With
    phi_k(g) = m-k+1-1/(k-1) - fix(g) + k!/(k-1) * [g = id],
suppose a class function psi = sum c_mu chi_mu has c_mu >= 0 and psi <= phi_k everywhere.
Positive definiteness gives sum_{P,Q in C} phi_k(P^-1 Q) >= 0, that is
    E(C) <= (m-k+1-1/(k-1)) |C| + k!/(k-1).
Adding over L cells,  T(L) <= m-k-1/(k-1) + k! L/((k-1) m!).
The right side is the line through the points (m!/k!, m-k) and (m!/(k-1)!, m-k+1).
Splitting each coset of S_k by the position of one reference attains it at every integer.
"""
import itertools, math, time
from fractions import Fraction as Q
import numpy as np
from scipy.optimize import linprog
from comun import partitions, character, class_size, save


def law(m, L):
    """Interpolation through (m!/k!, m-k). Returns the value and the active index k."""
    F = math.factorial(m)
    for k in range(m, 1, -1):
        if L*math.factorial(k-1) <= F:
            return m-k-Q(1, k-1)+Q(math.factorial(k)*L, (k-1)*F), k
    raise ValueError(L)


def construct(m, L):
    """Cosets of S_k by the first m-k slots, each cut by where one reference label sits."""
    F, (_, k) = math.factorial(m), law(m, L)
    cosets = {}
    for p in itertools.permutations(range(m)):
        cosets.setdefault(p[:m-k], []).append(p)
    extra, cells = L-len(cosets), []
    for prefix, group in cosets.items():
        parts = 1+min(k-1, extra)
        extra -= parts-1
        ref = min(set(range(m))-set(prefix))
        cut = {}
        for p in group:
            cut.setdefault(min(p.index(ref)-(m-k), parts-1), []).append(p)
        cells += cut.values()
    assert len(cells) == L and sum(map(len, cells)) == F and not extra
    return cells


def trace(m, cells):
    total = Q(0)
    for cell in cells:
        N = np.zeros((m, m), dtype=np.int64)
        for slot in range(m):
            np.add.at(N[slot], np.array(cell)[:, slot], 1)
        total += Q(int((N*N).sum()), len(cell))
    return total/math.factorial(m)-1


def phi(m, k, cls):
    return m-k+1-Q(1, k-1)-cls.count(1)+(Q(math.factorial(k), k-1) if len(cls) == m else 0)


def solve_exact(rows, rhs, guess):
    """Rational elimination. Free unknowns keep a rounded value from the numerical guess."""
    n, A = len(guess), [list(map(Q, r))+[Q(b)] for r, b in zip(rows, rhs)]
    pivots, r = [], 0
    for c in range(n):
        i = next((i for i in range(r, len(A)) if A[i][c]), None)
        if i is None:
            continue
        A[r], A[i] = A[i], A[r]
        A[r] = [v/A[r][c] for v in A[r]]
        for j in range(len(A)):
            if j != r and A[j][c]:
                f = A[j][c]
                A[j] = [u-f*v for u, v in zip(A[j], A[r])]
        pivots.append(c)
        r += 1
    x = [Q(g).limit_denominator(10**6) for g in guess]
    for i, c in enumerate(pivots):
        x[c] = A[i][n]-sum(A[i][j]*x[j] for j in range(n) if j not in pivots)
    return x


def certificate(m, k):
    """Find psi with HiGHS, then make it rational and re-check every inequality exactly.

    'excess' is the smallest exact v with psi <= phi_k + v for the rational psi. The proved
    bound is line + v. v = 0 closes the interval between m!/k! and m!/(k-1)! messages.
    """
    P = list(partitions(m))
    dim = [character(s, (1,)*m) for s in P]
    X = [[Q(character(s, c), d) for s, d in zip(P, dim)] for c in P]
    rhs = [phi(m, k, c) for c in P]
    scale = float(max(1, rhs[-1]))
    n, A = len(P), np.array(X, float)
    lp = linprog(np.r_[np.zeros(n), 1], A_ub=np.c_[A, -np.ones(n)],
                 b_ub=np.array(rhs, float)/scale, bounds=(0, None), method='highs-ds')
    c = lp.x[:n]*scale
    if lp.fun*scale < 1e-7:
        support = [i for i in range(n) if c[i] > 1e-7*scale]
        tight = [i for i in range(n) if float(rhs[i])-A[i]@c < 1e-6*scale]
        sol = solve_exact([[X[i][j] for j in support] for i in tight],
                          [rhs[i] for i in tight], c[support])
        weights = {P[j]: v for j, v in zip(support, sol)}
    else:
        weights = {P[j]: Q(c[j]).limit_denominator(10**9) for j in range(n) if c[j] > 1e-9}
    assert all(v >= 0 for v in weights.values())
    psi = [sum(v*character(s, cl)/Q(character(s, (1,)*m)) for s, v in weights.items()) for cl in P]
    excess = max(Q(0), max(a-b for a, b in zip(psi, rhs)))
    out = dict(k=k, L_from=math.factorial(m)//math.factorial(k),
               L_to=math.factorial(m)//math.factorial(k-1), excess=float(excess),
               closed=excess == 0)
    if excess == 0 and len(weights) < 7:
        out['psi_over_irreps'] = {str(s): str(v/character(s, (1,)*m)) for s, v in weights.items()}
    return out


def check_characters(m):
    P = list(partitions(m))
    for a in P:
        for b in P:
            s = sum(class_size(c)*character(a, c)*character(b, c) for c in P)
            assert s == (math.factorial(m) if a == b else 0)


def all_partitions_m3():
    """Every set partition of the six permutations. No bound is used."""
    S = [np.eye(3, dtype=int)[list(p)] for p in itertools.permutations(range(3))]
    best, count = {}, 0

    def grow(i, cells):
        nonlocal count
        if i == 6:
            count += 1
            t = sum(Q(int((sum(S[j] for j in c)**2).sum()), len(c)) for c in cells)/6-1
            best[len(cells)] = max(best.get(len(cells), Q(-1)), t)
            return
        for c in cells:
            c.append(i)
            grow(i+1, cells)
            c.pop()
        grow(i+1, cells+[[i]])
    grow(0, [])
    assert count == 203 and all(best[L] == law(3, L)[0] for L in range(1, 7))
    return dict(set_partitions=count, best={L: str(v) for L, v in sorted(best.items())})


def all_subsets_m4():
    """Largest E(C) for each size over all 2^24 cells, then a linear program over sizes.

    Any partition into L cells is a feasible point, so the program is an upper bound. It
    uses neither parity nor characters, and it meets the construction for every L.
    """
    S = np.array([np.eye(4, dtype=np.int32)[list(p)].ravel() for p in itertools.permutations(range(4))])
    bits = (np.arange(4096)[:, None] >> np.arange(12)) & 1
    low, high = bits@S[:12], bits@S[12:]
    size = bits.sum(1)
    nl, nh = (low**2).sum(1), (high**2).sum(1)
    top = np.zeros(25, dtype=np.int64)
    for i in range(0, 4096, 256):
        sq = nh[i:i+256, None]+nl[None]+2*(high[i:i+256]@low.T)
        np.maximum.at(top, (size[i:i+256, None]+size[None]).ravel(), sq.ravel())
    n = np.arange(1, 25)
    worst = 0.
    for L in range(1, 25):
        r = linprog(-top[1:]/n, A_eq=[np.ones(24), n], b_eq=[L, 24], bounds=(0, None))
        worst = max(worst, abs(-r.fun/24-1-float(law(4, L)[0])))
    assert worst < 1e-9
    return dict(cells=2**24, max_squared_norm_by_size=top[1:].tolist(), worst_gap_to_law=worst)


def local_search(m, L, rng, starts):
    """Best partition found by single moves. An attempt to beat the claimed optimum."""
    S = np.array([np.eye(m, dtype=int)[list(p)].ravel() for p in itertools.permutations(range(m))])
    best = 0.
    for _ in range(starts):
        lab = rng.permutation(np.r_[np.arange(L), rng.integers(L, size=len(S)-L)])
        N = np.stack([S[lab == a].sum(0) for a in range(L)])
        n = np.bincount(lab, minlength=L)
        sq = (N*N).sum(1)
        moved = True
        while moved:
            moved = False
            for i in rng.permutation(len(S)):
                a = lab[i]
                if n[a] == 1:
                    continue
                dot = N@S[i]
                gain = (sq+2*dot+m)/(n+1)-sq/n
                loss = sq[a]/n[a]-(sq[a]-2*dot[a]+m)/(n[a]-1)
                gain[a] = loss
                b = int(gain.argmax())
                if gain[b] > loss+1e-10:
                    for q, s in ((a, -1), (b, 1)):
                        N[q] += s*S[i]
                        n[q] += s
                        sq[q] = N[q]@N[q]
                    lab[i], moved = b, True
        best = max(best, (sq/n).sum()/len(S)-1)
    return best


def main():
    t0 = time.perf_counter()
    out = dict(all_partitions_m3=all_partitions_m3(), all_subsets_m4=all_subsets_m4(), closed={},
               certificates={})
    for m in range(3, 9):
        check_characters(m)
        out['certificates'][m] = [certificate(m, k) for k in range(2, m+1)]
        out['closed'][m] = all(c['closed'] for c in out['certificates'][m])
    assert all(out['closed'][m] for m in (3, 4, 5, 6))
    # Exact traces of the construction, every L up to m = 5 and a stride for m = 6.
    checked = 0
    for m, step in ((3, 1), (4, 1), (5, 1), (6, 17)):
        for L in range(1, math.factorial(m)+1, step):
            assert trace(m, construct(m, L)) == law(m, L)[0], (m, L)
            checked += 1
    out['constructions_checked'] = checked
    rng = np.random.default_rng(550619)
    rows = []
    for L in range(6, 20):
        found, value = local_search(5, L, rng, 12), float(law(5, L)[0])
        assert found <= value+1e-9
        old = min(Q(L-1, 4), Q(3, 2)+Q(3*L, 120), 2+Q(2*L, 120))
        rows.append(dict(L=L, exact=str(law(5, L)[0]), previous_upper_bound=str(old),
                         best_local_search=round(found, 6)))
    out['open_strip_m5'] = rows
    out['curve_m5'] = {L: str(law(5, L)[0]) for L in (1, 2, 4, 5, 8, 16, 20, 32, 60, 64, 120)}
    save('e_tramos', out, t0)


if __name__ == '__main__':
    main()
