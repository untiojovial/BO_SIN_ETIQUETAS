"""Theorem B and the 496 / 15 example: chi-square identity, true KL, constants, hypotheses."""
import itertools, math, time
from fractions import Fraction as Q
import numpy as np
from scipy.special import logsumexp, ndtri, ndtr
from comun import save

A = np.array([1., -.5, -.5])


def grid(dim, degree):
    x, w = np.polynomial.hermite_e.hermegauss(degree)
    X = np.stack([g.ravel() for g in np.meshgrid(*[x]*dim, indexing='ij')], 1)
    W = np.prod(np.stack([g.ravel() for g in np.meshgrid(*[w]*dim, indexing='ij')], 1), 1)
    return X, W/(2*np.pi)**(dim/2)


def log_mix(z, mean):
    """log of the anonymous density over the standard normal density."""
    P = np.array(list(itertools.permutations(mean)))
    return logsumexp(z@P.T, axis=1)-np.log(len(P))-.5*mean@mean


def kl(x, y, degree=44):
    X, W = grid(len(x), degree)
    z = X+x                       # by symmetry one ordering of the first law is enough
    return float(W@(log_mix(z, x)-log_mix(z, y)))


def chi2_phi(x, y):
    """Integral of (p-q)^2/phi from Gaussian inner products."""
    P = np.array(list(itertools.permutations(range(len(x)))))
    f = lambda a, b: np.exp(b[P]@a).mean()
    return float(f(x, x)-2*f(x, y)+f(y, y))


def hermite_exact():
    """E He_k(mu+Z) = mu^k as an identity between polynomials with integer coefficients."""
    moment = lambda j: 0 if j % 2 else math.prod(range(1, j, 2))
    he = [[1], [0, 1]]
    for k in range(1, 9):
        nxt = [0]+he[k]
        for i, c in enumerate(he[k-1]):
            nxt[i] -= k*c
        he.append(nxt)
    for k, coef in enumerate(he):
        poly = [0]*(k+1)
        for j, c in enumerate(coef):
            for i in range(j+1):
                poly[i] += c*math.comb(j, i)*moment(j-i)
        assert poly == [0]*k+[1]
    return len(he)-1


def tensor_series(rng):
    """chi2 = sum_k delta^2k/k! |M_k(a)-M_k(b)|^2, with tensors formed explicitly."""
    worst = 0.
    for _ in range(4):
        a, b = rng.normal(size=(2, 3))
        a, b = a-a.mean(), b-b.mean()
        d, total = .4, 0.
        Pa, Pb = (np.array(list(itertools.permutations(v))) for v in (a, b))
        for k in range(1, 9):
            def tensor(V):
                T = V
                for _ in range(k-1):
                    T = np.einsum('ni,nj->nij', T, V).reshape(len(V), -1)
                return T.mean(0)
            total += d**(2*k)/math.factorial(k)*np.sum((tensor(Pa)-tensor(Pb))**2)
        worst = max(worst, abs(total/chi2_phi(d*a, d*b)-1))
    assert worst < 1e-5
    return worst


def panorama():
    """The menu before the repair. Certified floor against numerical KL and a simulated test."""
    rows = []
    target = .9*math.log(19)
    rng = np.random.default_rng(496015)
    for d in (.25, .5, .75, 1.):
        x = d*A
        D = chi2_phi(x, -x)
        s = .75*d*d
        assert abs(D/(16/3*math.sinh(s)*math.sinh(s/2)**2)-1) < 1e-8
        cap, true = .5*math.exp(s)*D, kl(x, -x)
        assert abs(true/kl(x, -x, 36)-1) < 1e-6 and true < cap
        # log-likelihood ratio of one batch under the positive profile
        z = x+rng.normal(size=(2_000_000, 3))
        l = log_mix(z, x)-log_mix(z, -x)
        rows.append(dict(delta=d, chi2=D, kl_cap=cap, kl=true, certified_floor=math.ceil(target/cap),
                         floor_with_numerical_kl=math.ceil(target/true),
                         clt_size_of_optimal_test=round((-ndtri(.05)*l.std()/l.mean())**2, 1)))
    assert rows[1]['certified_floor'] == 496
    return rows


def repaired():
    """After adding {u0, v1, f0}: means +-(1, 1/2, 0). Sum rule against the likelihood ratio."""
    rng, d, reps = np.random.default_rng(15), .5, 400_000
    x = d*np.array([1., .5, 0.])
    total, out = np.zeros(reps), {}
    for n in range(1, 17):
        z = x+rng.normal(size=(reps, 3))
        total += log_mix(z, x)-log_mix(z, -x)
        if n >= 13:
            out[n] = dict(sum_rule=float(ndtr(-1.5*d*math.sqrt(n/3))),
                          likelihood_ratio=float((total < 0).mean()))
    assert out[15]['sum_rule'] < .05 < out[14]['sum_rule']
    return dict(errors=out, monte_carlo_se=round(math.sqrt(.05*.95/reps), 5),
                kl_per_batch=kl(x, -x), floor=math.ceil(.9*math.log(19)/kl(x, -x)))


def hypotheses():
    """What happens to the constant or the exponent when an assumption moves with delta."""
    base = kl(.1*A, -.1*A)
    gap = {str(g): kl(.1*g*A, -.1*g*A)/base for g in (1., .5)}
    assert abs(gap['0.5']*64-1) < .02, gap
    slopes = {}
    for s in (0, 1, 2, 3):
        v = []
        for d in (.05, .025):
            e = np.array([d**s, 0, 0])*.5
            v.append(chi2_phi(d*(A+e), -d*A))
        slopes[str(s)] = math.log2(v[0]/v[1])
    for s, want in ((0, 2), (1, 4), (2, 6), (3, 6)):
        assert abs(slopes[str(s)]-want) < .15, slopes
    return dict(kl_ratio_when_the_gap_is_scaled=gap, slope_when_profiles_differ_by_delta_to_s=slopes)


def main():
    t0 = time.perf_counter()
    rng = np.random.default_rng(90210)
    a = rng.normal(size=3)
    a -= a.mean()
    low = float(np.min(log_mix(rng.normal(size=(200_000, 3))*2, a)))
    assert low >= -.5*a@a-1e-12
    out = dict(hermite_degrees=hermite_exact(), tensor_series_error=tensor_series(rng),
               density_floor=dict(minimum_seen=low, bound=float(-.5*a@a)),
               before_repair=panorama(), after_repair=repaired(), hypotheses=hypotheses())
    save('b_tasas', out, t0)


if __name__ == '__main__':
    main()
