"""Theorem A, d* <= min(b, 2r+1): attacks, broken hypotheses and the smallest hard case."""
import itertools, math, time
from fractions import Fraction as Q
import numpy as np
from comun import save


def rank_exact(M):
    A, r = [list(map(Q, row)) for row in M], 0
    for c in range(len(A[0])):
        i = next((i for i in range(r, len(A)) if A[i][c]), None)
        if i is None:
            continue
        A[r], A[i] = A[i], A[r]
        for j in range(r+1, len(A)):
            f = A[j][c]/A[r][c]
            if f:
                A[j] = [u-f*v for u, v in zip(A[j], A[r])]
        r += 1
        if r == len(A):
            break
    return r


def degree(menu, x, y):
    """First power sum that differs. Batches may repeat an arm; integer or Fraction data."""
    for k in range(1, max(map(len, menu))+1):
        if any(sum(x[i]**k-y[i]**k for i in e) for e in menu):
            return k
    return math.inf


def winner(x):
    return x.index(max(x)) if x.count(max(x)) == 1 else None


def random_attack(rng, trials):
    """Menus and integer profiles sampled near the kernel, where high degrees live."""
    seen, tested = {}, 0
    for _ in range(trials):
        n = int(rng.integers(4, 8))
        pool = [e for b in range(2, n+1) for e in itertools.combinations(range(n), b)]
        # Half of the trials use only batches on which x and -x have equal power sums 1 and 2.
        x = [int(v) for v in rng.integers(-4, 5, size=n)]
        y = [-v for v in x] if rng.random() < .5 else [int(v) for v in rng.permutation(x)]
        same = [e for e in pool if sum(x[i]-y[i] for i in e) == 0
                and sum(x[i]**2-y[i]**2 for i in e) == 0]
        pick = same if len(same) >= 3 and rng.random() < .8 else pool
        menu = [pick[i] for i in rng.choice(len(pick), size=min(len(pick), int(rng.integers(3, 14))),
                                            replace=False)]
        A = [[int(i in e) for i in range(n)] for e in menu]
        cols = set(zip(*A))
        if len(cols) < n or (0,)*len(menu) in cols or None in (winner(x), winner(y)):
            continue
        if winner(x) == winner(y):
            continue
        r, d = n-rank_exact(A), degree(menu, x, y)
        assert d <= min(max(map(len, menu)), 2*r+1), (menu, x, y)
        tested += 1
        seen[f'r={r},d={d}'] = seen.get(f'r={r},d={d}', 0)+1
    return dict(admissible=tested, counts=dict(sorted(seen.items())))


def smallest_degree_three():
    """With nullity one, degree 3 forces x = c+w, y = c-w on the support of the kernel w.

    From A(x-y) = A(x^2-y^2) = 0 both differences are multiples of w, so x+y is constant
    where w is nonzero. Hence d = 3 iff A w = 0, A w^3 != 0 and w has a unique maximum and a
    unique minimum. For each kernel line the richest menu is every batch with zero w-sum.
    """
    found = {}
    for n in (3, 4, 5):
        rows = [e for b in range(2, n+1) for e in itertools.combinations(range(n), b)]
        lines, examples = set(), []
        for sub in itertools.combinations(rows, n-1):
            M = np.array([[int(i in e) for i in range(n)] for e in sub], float)
            w = [round((-1)**j*np.linalg.det(np.delete(M, j, 1))) for j in range(n)]
            if not any(w):
                continue
            g = math.gcd(*w)
            s = 1 if next(v for v in w if v) > 0 else -1
            lines.add(tuple(s*v//g for v in w))
        for w in sorted(lines):
            menu = [e for e in rows if sum(w[i] for i in e) == 0]
            A = [[int(i in e) for i in range(n)] for e in menu]
            cols = set(zip(*A))
            unique = w.count(max(w)) == w.count(min(w)) == 1 and max(w) > 0 > min(w)
            cubic = any(sum(w[i]**3 for i in e) for e in menu)
            if unique and cubic and len(cols) == n and (0,)*len(menu) not in cols:
                assert n-rank_exact(A) == 1
                examples.append((w, menu))
        found[n] = dict(kernel_lines=len(lines), degree_three=len(examples))
        if examples:
            w, menu = min(examples, key=lambda t: (max(map(abs, t[0])), len(t[1])))
            x, y = list(w), [-v for v in w]
            assert degree(menu, x, y) == 3 and winner(x) != winner(y)
            found[n]['example'] = dict(x=x, y=y, menu=menu)
    return found


def polygons():
    """The values cos(2 pi j/m) are the roots of T_m(t) - 1 and their opposites, for odd m,
    of T_m(t) + 1. The two polynomials differ only in the constant term. Newton's identities
    give equal power sums below m and a difference m 2^(2-m) at m. No trigonometric sums."""
    out = {}
    for r in range(1, 9):
        m = 2*r+1
        a, b = [Q(1)], [Q(0), Q(1)]
        for _ in range(m-1):
            c = [Q(0)]+[2*v for v in b]
            for i, v in enumerate(a):
                c[i] -= v
            a, b = b, c
        assert b[m] == 2**(m-1) and sum(b) == 1

        def sums(const):
            e = [Q(1)]+[(-1)**k*(b[m-k]+(const if k == m else 0))/b[m] for k in range(1, m+1)]
            p = [Q(m)]
            for k in range(1, m+1):
                p.append(sum((-1)**(j-1)*e[j]*p[k-j] for j in range(1, k))+(-1)**(k-1)*k*e[k])
            return p
        up, down = sums(-1), sums(1)
        assert up[:m] == down[:m] and up[m]-down[m] == Q(m, 2**(m-2))
        out[r] = str(up[m]-down[m])
    return out


def broken_hypotheses():
    cases = {}

    def add(name, menu, x, y, expected, lesson):
        d = degree(menu, x, y)
        assert d == expected, (name, d)
        cases[name] = dict(menu=menu, x=x, y=y, degree='inf' if d == math.inf else d, lesson=lesson)
    add('duplicate_columns', [(0, 1), (0, 1, 2)], [3, 1, 0], [1, 3, 0], math.inf,
        'arms 0 and 1 always travel together')
    add('uncovered_arm', [(0, 1)], [1, 0, 5], [1, 0, -5], math.inf, 'arm 2 is never measured')
    add('tied_winners', [(0, 1), (2, 3), (0, 2), (1, 3)], [1, 0, 0, 1], [0, 1, 1, 0], math.inf,
        'columns are distinct and cover, yet the winner sets {0,3} and {1,2} are disjoint')
    add('repeated_arm', [(0, 0, 1), (0, 1)], [3, 1], [1, 3], 1,
        'repeating an arm inside a batch is a different menu: columns (2,1) and (1,1) now differ')
    return cases


def main():
    t0 = time.perf_counter()
    rng = np.random.default_rng(880061)
    out = dict(random_attack=random_attack(rng, 30000), polygons=polygons(),
               smallest_degree_three=smallest_degree_three(), broken_hypotheses=broken_hypotheses())
    save('a_nulidad', out, t0)


if __name__ == '__main__':
    main()
