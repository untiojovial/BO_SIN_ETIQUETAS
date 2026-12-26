"""The 1,055,839 / 21 example with interval arithmetic, plus what the certificates leave out."""
import itertools, math, time
from collections import Counter
from fractions import Fraction as Q
import numpy as np
from mpmath import iv, mp
from scipy.special import logsumexp, ndtri
from comun import save

T = (3, 1, -1, -3)                                   # x = T/3, delta = 1/2
PERMS = list(itertools.permutations(range(4)))
SIGN = [(-1)**sum(p[i] > p[j] for i in range(4) for j in range(i+1, 4)) for p in PERMS]
iv.dps = 60


def parity():
    """Enclosure of n >= 0.9 log 19 / KL_cap. The determinant is expanded, not factored."""
    D = iv.mpf(0)
    for p, s in zip(PERMS, SIGN):
        D += s*iv.exp(iv.mpf(sum(T[i]*T[j] for i, j in enumerate(p)))/36)
    cap = iv.exp(iv.mpf(5)/18)*(4*D/24)/2
    n = iv.mpf(9)/10*iv.log(iv.mpf(19))/cap
    assert n.a > 1055838 and n.b < 1055839
    return dict(chi2=mp.nstr(mp.mpf(((4*D/24).a)), 12), kl_cap=mp.nstr(mp.mpf(cap.b), 12),
                enclosure=[mp.nstr(mp.mpf(n.a), 25), mp.nstr(mp.mpf(n.b), 25)], fixed_lots=1055839)


def phi_neg(z):
    """Pr(N < -z) for an interval z. Alternating Taylor series, remainder added explicitly."""
    term, total, k = z, iv.mpf(0), 0
    while True:
        total += term/(2*k+1)
        k += 1
        term = -term*z*z/(2*k)
        bound = abs(term/(2*k+1)).b
        if k > 60 and bound < iv.mpf(10)**-30:
            break
    total += iv.mpf([-bound, bound])
    return iv.mpf(1)/2-total/iv.sqrt(2*iv.pi)


def order_bit():
    """Sum rule of the relative-order bit: sum S t'Y > 0. Mean A/6 and variance 20 per batch."""
    step = Counter((1 if p.index(0) < p.index(3) else -1)*sum(T[i]*T[j] for i, j in enumerate(p))
                   for p in PERMS)
    law, out = {0: 1}, {}
    for n in range(1, 22):
        new = Counter()
        for u, w in law.items():
            for a, c in step.items():
                new[u+a] += w*c
        law = new
        if n >= 20:
            root = 6*iv.sqrt(iv.mpf(20*n))
            e = iv.mpf(0)
            for a, w in law.items():
                e += iv.mpf(w)*phi_neg(iv.mpf(a)/root)
            e /= iv.mpf(24)**n
            out[n] = [mp.nstr(mp.mpf(e.a), 15), mp.nstr(mp.mpf(e.b), 15)]
            assert (e.a > .05) if n == 20 else (e.b < .05)
    return dict(frequencies={str(k): v for k, v in sorted(step.items())}, error_enclosure=out)


def densities(z, code):
    """log densities over the standard normal under x and y, message included, all messages."""
    x = np.array(T)/6
    y = x[[3, 1, 2, 0]]
    P, code = np.array(PERMS), np.array(code)
    out = []
    for v in (x, y):
        e = z@v[P].T-.5*v@v
        out.append(np.stack([logsumexp(e[:, code == s], axis=1) for s in np.unique(code)], 1)-math.log(24))
    return out


def true_kl():
    """Tensor quadrature centred at the origin with importance ratio exp of the log density."""
    t, w = np.polynomial.hermite_e.hermegauss(20)
    z = np.stack([g.ravel() for g in np.meshgrid(*[t]*4, indexing='ij')], 1)
    W = np.prod(np.stack([g.ravel() for g in np.meshgrid(*[w]*4, indexing='ij')], 1), 1)/(2*np.pi)**2
    order = [int(p.index(0) < p.index(3)) for p in PERMS]
    out, target = {}, .9*math.log(19)
    for name, code in (('parity', SIGN), ('order', order), ('labels', range(24))):
        a, b = densities(z, list(code))
        p, q = np.exp(a), np.exp(b)
        mass = np.bincount(np.unique(list(code), return_inverse=True)[1])/24    # law of S
        kl, chi = float(W@((p-q)*(a-b)).sum(1)/2), float(W@((p-q)**2/mass).sum(1))
        out[name] = dict(kl=kl, chi2=chi, floor=math.ceil(target/kl))
    # With tiny KL the optimal fixed-size test is Gaussian: variance of the statistic is 2 KL n.
    out['parity']['clt_size_of_optimal_test'] = round(2*ndtri(.05)**2/out['parity']['kl'])
    assert abs(out['parity']['chi2']/3.80224701e-6-1) < 1e-6
    return out


def optimal_order_test():
    """Likelihood ratio with (Y, S) against the certified sum rule. Simulation, not a proof."""
    rng, reps = np.random.default_rng(2105), 400_000
    order = np.array([int(p.index(0) < p.index(3)) for p in PERMS])
    P, x = np.array(PERMS), np.array(T)/6
    llr, total, out = np.zeros(reps), np.zeros(reps), {}
    for n in range(1, 22):
        k = rng.integers(24, size=reps)
        z = x[P[k]]+rng.normal(size=(reps, 4))
        a, b = densities(z, order)
        row = np.arange(reps)
        llr += (a-b)[row, order[k]]
        total += (2*order[k]-1)*(z@np.array(T))
        if n >= 18:
            out[n] = dict(likelihood_ratio=float((llr < 0).mean()), sum_rule=float((total < 0).mean()))
    return dict(errors=out, monte_carlo_se=round(math.sqrt(.05*.95/reps), 5))


def main():
    t0 = time.perf_counter()
    save('f_certificados', dict(parity=parity(), order_bit=order_bit(), numerical_kl=true_kl(),
                                optimal_order_test=optimal_order_test()), t0)


if __name__ == '__main__':
    main()
