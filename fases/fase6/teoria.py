"""Exact checks of the per-response identity limit (manuscript, Section 7). Fractions only, except the plane search.

A response carries one of K labels, fixed for its candidate before any outcome exists.
"""
from fractions import Fraction as Q
from itertools import permutations, product
from math import factorial, prod
from pathlib import Path
import json, time

HERE = Path(__file__).resolve().parent


def message_information(f):
    """G of the message 'label of every slot', by enumerating all placements."""
    m, cells = len(f), {}
    for p in permutations(range(m)):                              # p[slot] = candidate
        cells.setdefault(tuple(f[c] for c in p), []).append(p)
    G = [[Q(0)]*m for _ in range(m)]
    for ps in cells.values():
        D = [[Q(sum(p[j] == i for p in ps), len(ps))-Q(1, m) for i in range(m)] for j in range(m)]
        for a in range(m):
            for b in range(m):
                G[a][b] += Q(len(ps), factorial(m))*sum(D[j][a]*D[j][b] for j in range(m))
    return G, len(cells)


def between(f):
    """Projector on contrasts that are constant inside each label."""
    m = len(f)
    return [[(Q(1, f.count(f[a])) if f[a] == f[b] else Q(0))-Q(1, m) for b in range(m)] for a in range(m)]


def effective(n, f):
    """Poisson information at a tie with rate one, after removing a shift common to the round."""
    m, N = len(n), sum(n)
    total = {s: sum(x for x, g in zip(n, f) if g == s) for s in set(f)}
    return [[(n[a]*n[b]/total[f[a]] if f[a] == f[b] and n[a]*n[b] else Q(0))-n[a]*n[b]/N for b in range(m)] for a in range(m)]


trace = lambda G: sum(G[i][i] for i in range(len(G)))


def plane(K):
    """Parallel classes of the affine plane of prime order K: K+1 ways to label K*K candidates."""
    return [[(y-a*x) % K for x in range(K) for y in range(K)] for a in range(K)]+[[x for x in range(K) for _ in range(K)]]


def law(m, L):
    """Exact T(L) of Theorem 3."""
    k = next(k for k in range(2, m+1) if factorial(m) >= L*factorial(k-1) and L*factorial(k) >= factorial(m))
    return m-k-Q(1, k-1)+Q(factorial(k)*L, (k-1)*factorial(m))


def main():
    t0, out = time.perf_counter(), {}
    # 1. The message 'one label per response' carries exactly the between-label projector.
    rows = []
    for m in (3, 4, 5):
        seen = set()
        for f in product(range(m), repeat=m):
            sizes = tuple(sorted((f.count(s) for s in set(f)), reverse=True))
            if sizes in seen:
                continue
            seen.add(sizes)
            G, L = message_information(f)
            assert G == between(f) and L == factorial(m)//prod(map(factorial, sizes)) and trace(G) == len(sizes)-1
            rows.append(dict(m=m, sizes=sizes, messages=L, trace=str(trace(G)), best_joint_message=str(law(m, L)) if L > 1 else '0'))
            assert L == 1 or trace(G) <= law(m, L)
    out['response_labels'] = rows
    # 2. Rotating labels along a plane sees every contrast equally, in the fewest possible rounds.
    out['planes'] = []
    for K in (2, 3, 5, 7):
        m, classes = K*K, plane(K)
        G = [[Q(0)]*m for _ in range(m)]
        for f in classes:
            B = between(f)
            G = [[x+y/len(classes) for x, y in zip(r, s)] for r, s in zip(G, B)]
        want = Q(K-1, m-1)
        assert all(G[a][b] == want*(Q(a == b)-Q(1, m)) for a in range(m) for b in range(m))
        assert len(classes) == Q(m-1, K-1)
        out['planes'].append(dict(labels=K, candidates=m, rounds=len(classes), eigenvalue=str(want)))
    # 3. Exposure: one candidate per label reaches the bound; sharing labels keeps a fraction K/m of it.
    out['exposure'] = []
    for m, K in ((6, 2), (6, 3), (12, 4)):
        N = Q(1)
        single = effective([N/K]*K+[Q(0)]*(m-K), list(range(K))+[0]*(m-K))
        shared = effective([N/m]*m, [i % K for i in range(m)])
        bound = N*(1-Q(1, K))
        assert trace(single) == bound and trace(shared) == bound*Q(K, m)
        worst = max(trace(effective(list(map(Q, n)), f))/sum(n) for n in product(range(3), repeat=m) if sum(n) for f in
                    ([i % K for i in range(m)], [min(i, K-1) for i in range(m)])) if m == 6 else None
        assert worst is None or worst <= bound
        out['exposure'].append(dict(candidates=m, labels=K, one_per_label=str(trace(single)), shared=str(trace(shared)),
                                    largest_on_grid=str(worst) if worst is not None else None))
    # 4. The numbers of the deployed case.
    out['deployed'] = [dict(candidates=10**d, labels=100, rounds_to_see_every_contrast=-(-(10**d-1)//99)) for d in (3, 4)]
    out['seconds'] = round(time.perf_counter()-t0, 2)
    (HERE/'resultados').mkdir(exist_ok=True)
    (HERE/'resultados/teoria.json').write_text(json.dumps(out, indent=1)+'\n')
    print('teoria PASS', out['deployed'], out['seconds'], 's')


if __name__ == '__main__':
    main()
