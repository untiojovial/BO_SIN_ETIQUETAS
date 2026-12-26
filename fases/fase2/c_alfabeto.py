"""Theorem C: trace bound (L-1)/(m-1), its rotation, and what breaks when values leak."""
import itertools, math, time
from fractions import Fraction as Q
import numpy as np
from scipy.special import logsumexp
from comun import save


def exact_information(m, channel):
    """channel[p][s] = Pr(s | p) with rational entries. Null messages are skipped."""
    perms = list(itertools.permutations(range(m)))
    F, G = len(perms), [[Q(0)]*m for _ in range(m)]
    active = 0
    for s in range(len(channel[0])):
        ps = sum(row[s] for row in channel)/F
        if ps == 0:
            continue
        active += 1
        D = [[sum(channel[a][s] for a, p in enumerate(perms) if p[slot] == arm)/(F*ps)-Q(1, m)
              for arm in range(m)] for slot in range(m)]
        for i in range(m):
            for j in range(m):
                G[i][j] += ps*sum(D[k][i]*D[k][j] for k in range(m))
    return G, active


def random_channels(rng):
    worst = Q(0)
    for m, reps in ((3, 60), (4, 12)):
        F = math.factorial(m)
        for _ in range(reps):
            L = int(rng.integers(2, 7))
            raw = rng.integers(0, 5, size=(F, L))*(rng.random((F, L)) < .6)
            raw[:, L-1] = 0                                  # a message of probability zero
            raw[:, 0] += raw.sum(1) == 0
            chan = [[Q(int(v), int(sum(row))) for v in row] for row in raw]
            G, active = exact_information(m, chan)
            tr = sum(G[i][i] for i in range(m))
            assert tr <= Q(active-1, m-1) and active < L
            assert all(sum(row) == 0 for row in G)
            worst = max(worst, tr/Q(max(1, active-1), m-1))
    return dict(channels=72, largest_fraction_of_bound=float(worst))


def variance_lemma(rng):
    for m in range(2, 7):
        B = rng.integers(-9, 10, size=(m, m))
        B = m*m*B-m*B.sum(1, keepdims=True)-m*B.sum(0, keepdims=True)+B.sum()
        second = sum(int(sum(B[i, p[i]] for i in range(m)))**2 for p in itertools.permutations(range(m)))
        assert Q(second, math.factorial(m)) == Q(int((B*B).sum()), m-1)
    return 'exact for m = 2..6'


def rotation():
    rows = []
    for m in range(2, 6):
        perms = list(itertools.permutations(range(m)))
        for L in range(2, m+1):
            total = [[Q(0)]*m for _ in range(m)]
            smallest = []
            for arm in range(m):
                chan = [[Q(int(p.index(arm)*L//m == s)) for s in range(L)] for p in perms]
                G, _ = exact_information(m, chan)
                total = [[a+b for a, b in zip(u, v)] for u, v in zip(total, G)]
                eig = np.linalg.eigvalsh(np.array(total, float))
                smallest.append(round(float(eig[1]), 12))
            target = Q(L-1, (m-1)**2)
            assert all(total[i][j]/m == target*(int(i == j)-Q(1, m)) for i in range(m) for j in range(m))
            if L == 2:
                rows.append(dict(m=m, L=L, average=str(target),
                                 smallest_eigenvalue_after_each_round=smallest))
    return rows


def kl_expansion():
    """KL/delta^2 against (x-y)' G (x-y)/2 for m = 3 and the first-slot bit, by quadrature."""
    t, w = np.polynomial.hermite_e.hermegauss(40)
    X = np.stack([g.ravel() for g in np.meshgrid(t, t, t, indexing='ij')], 1)
    W = np.prod(np.stack([g.ravel() for g in np.meshgrid(w, w, w, indexing='ij')], 1), 1)/(2*np.pi)**1.5
    perms = np.array(list(itertools.permutations(range(3))))
    x, y = np.array([1., 0., -.4]), np.array([.2, .7, -.3])
    G, _ = exact_information(3, [[Q(int(p[0] == 0)), Q(int(p[0] != 0))] for p in perms.tolist()])
    predicted = .5*(x-y)@np.array(G, float)@(x-y)
    ratios = {}
    for d in (.2, .1, .05):
        total = 0.
        for s in (0, 1):
            rows = perms[(perms[:, 0] == 0) == bool(s)]
            for p in rows:                                   # integrate each component exactly
                z = X+d*x[p]
                lx, ly = (logsumexp(d*z@v[rows].T, axis=1)-.5*d*d*v@v for v in (x, y))
                total += W@(lx-ly)/6
        ratios[str(d)] = float(total/d**2/predicted)
    assert abs(ratios['0.05']-1) < .02
    return dict(ratio_to_quadratic_term=ratios)


def leaking_recorder():
    """If the bit asks whether arm 1 holds the largest reading, the bound no longer applies."""
    y = np.random.default_rng(77).normal(size=(2_000_000, 3))
    trace = .75*((y.max(1)-y.mean(1))**2).mean()
    exact = .75*(1+math.sqrt(3)/(2*math.pi)-1/3)
    assert abs(trace-exact) < 5e-3 and exact > .5
    return dict(bound_for_blind_recorder=.5, trace_when_values_are_read=exact)


def main():
    t0 = time.perf_counter()
    rng = np.random.default_rng(311)
    save('c_alfabeto', dict(variance_lemma=variance_lemma(rng), random_channels=random_channels(rng),
                            rotation=rotation(), kl_expansion=kl_expansion(),
                            leaking_recorder=leaking_recorder()), t0)


if __name__ == '__main__':
    main()
