"""Reliability indicator of page 29: exact identity, crossover, miscalibration, no-gap priors.

Lemma. Let the ordered reading be correct with probability q given R, and uniformly permuted
otherwise. For any x, y and one batch, averaging over permutations is an orthogonal projection
in L2(phi), so
    int (p_x - p_y)^2 / phi = (1 - q^2) D_anon + q^2 D_label,
and after averaging over R the distance is (1 - kappa) D_anon + kappa D_label with
kappa = E q(R)^2. This replaces the factor-two inequality in the text by an equality.
"""
import itertools, math, time
import numpy as np
from scipy.special import logsumexp
from comun import save

A = np.array([1., -.5, -.5])
P3 = np.array(list(itertools.permutations(range(3))))


def distances(x, y):
    f = lambda a, b: np.exp(b[P3]@a).mean()
    return f(x, x)-2*f(x, y)+f(y, y), math.exp(x@x)-2*math.exp(x@y)+math.exp(y@y)


def log_density(z, x, q):
    anon = logsumexp(z@x[P3].T, axis=1)-math.log(6)
    return np.logaddexp(np.log1p(-q)+anon if q < 1 else -np.inf, np.log(q)+z@x)-.5*x@x


def grid(n=40):
    t, w = np.polynomial.hermite_e.hermegauss(n)
    z = np.stack([g.ravel() for g in np.meshgrid(t, t, t, indexing='ij')], 1)
    W = np.prod(np.stack([g.ravel() for g in np.meshgrid(w, w, w, indexing='ij')], 1), 1)
    return z, W/(2*np.pi)**1.5


Z, W = grid()


def identity(rng):
    worst = 0.
    for _ in range(6):
        x, y = .4*rng.normal(size=(2, 3))
        q = rng.random()
        direct = W@(np.exp(log_density(Z, x, q))-np.exp(log_density(Z, y, q)))**2
        a, l = distances(x, y)
        worst = max(worst, abs(direct/((1-q*q)*a+q*q*l)-1))
    assert worst < 1e-8
    return worst


def kl(d, q):
    a, b = log_density(Z, d*A, q), log_density(Z, -d*A, q)
    return float(W@((np.exp(a)-np.exp(b))*(a-b))/2)


def crossover():
    """eps = delta^s. Visible indicator: kappa = eps. Hidden: kappa = eps^2. Degree d = 3."""
    out = {}
    ds = (.04, .02, .01)
    for s in (1, 2, 3, 4, 5):
        visible = [d**s*kl(d, 1.)+(1-d**s)*kl(d, 1e-300) for d in ds]
        hidden = [kl(d, d**s) for d in ds]
        want = (min(6, 2+s), min(6, 2+2*s))
        got = tuple(math.log2(v[1]/v[2]) for v in (visible, hidden))
        out[s] = dict(slope_visible=got[0], predicted_visible=want[0], slope_hidden=got[1],
                      predicted_hidden=want[1])
        assert max(abs(g-w) for g, w in zip(got, want)) < .3, (s, got, want)
    return out


def miscalibration(rng):
    """Weights qhat instead of q. Signal delta E[q qhat], noise E[qhat^2]: effective kappa
    (E q qhat)^2/E qhat^2 <= kappa. The ranking stays consistent, the posterior does not."""
    eps, sens, false_alarm, d, n, reps = .3, .9, .2, .5, 150, 4000
    p1 = eps*sens+(1-eps)*false_alarm
    q = np.array([eps*(1-sens)/(1-p1), eps*sens/p1])            # Pr(correct | R)
    pr = np.array([1-p1, p1])
    out = {}
    profiles = np.array([[1., 0., -1.]])[0][P3]
    x = d*profiles[0]
    B = rng.random((reps, n)) < eps
    R = np.where(B, rng.random((reps, n)) < sens, rng.random((reps, n)) < false_alarm).astype(int)
    order = np.where(B[..., None], np.arange(3), P3[rng.integers(6, size=(reps, n))])
    Y = x[order]+rng.normal(size=(reps, n, 3))
    anon = logsumexp(Y@(d*profiles).T, axis=2)-math.log(6)
    lab = Y@(d*profiles).T
    for name, qh in (('calibrated', q), ('overconfident', np.array([.3, .95])),
                     ('ignored', np.array([eps, eps])), ('inverted', q[::-1])):
        S = np.einsum('rt,rti->ri', qh[R], Y-Y.mean(2, keepdims=True))
        ll = np.logaddexp(np.log1p(-qh[R])[..., None]+anon[..., None],
                          np.log(qh[R])[..., None]+lab).sum(1)
        post = np.exp(ll-logsumexp(ll, axis=1, keepdims=True))
        best = np.stack([post[:, profiles[:, a] == 1].sum(1) for a in range(3)], 1)
        pick = best.argmax(1)
        out[name] = dict(kappa_effective=float((pr@(q*qh))**2/(pr@qh**2)),
                         moment_rule_hit=float((S.argmax(1) == 0).mean()),
                         bayes_rule_hit=float((pick == 0).mean()),
                         mean_reported_confidence=float(best.max(1).mean()))
    kappa = float(pr@q**2)
    assert eps**2 <= kappa <= eps and out['calibrated']['kappa_effective'] <= kappa+1e-12
    assert all(v['kappa_effective'] <= kappa+1e-12 for v in out.values())
    return dict(eps=eps, kappa=kappa, rounds=n, histories=reps, decoders=out)


def no_gap_prior(rng):
    """The Matern prior of the pilot has no gap: Pr(gap <= g) is linear in g near zero, so
    E[1/gap^2] diverges and the compact-class rate does not transfer."""
    X = np.linspace(0, 1, 6)
    r = np.sqrt(5)*np.abs(X[:, None]-X)/.24
    f = rng.normal(size=(1_000_000, 6))@np.linalg.cholesky((1+r+r*r/3)*np.exp(-r)).T
    f.sort(1)
    gap = f[:, -1]-f[:, -2]
    out = {str(g): float((gap <= g).mean()/g) for g in (.04, .02, .01)}
    v = list(out.values())
    assert max(v)/min(v) < 1.1
    trunc = {str(g): float((1/np.maximum(gap, g)**2).mean()) for g in (.1, .01, .001)}
    return dict(probability_over_g=out, truncated_mean_inverse_square_gap=trunc)


def main():
    t0 = time.perf_counter()
    rng = np.random.default_rng(290029)
    save('h_fiabilidad', dict(identity_worst_error=identity(rng), crossover=crossover(),
                              miscalibration=miscalibration(rng), no_gap=no_gap_prior(rng)), t0)


if __name__ == '__main__':
    main()
