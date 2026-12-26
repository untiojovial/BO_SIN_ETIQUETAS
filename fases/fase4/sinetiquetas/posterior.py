"""Exact posteriors over the objective, summing over every placement of the batch.

Both classes share one object, the association table. For slot readings y it holds, for each
placement p, the joint posterior weight of p and the weighted mean vector. A question groups
placements, so the value of every question comes from the same table.
"""
import numpy as np
from scipy.special import logsumexp
from .questions import orders


def symbol_likelihood(question, message, flip=0.):
    """Pr(message | placement) up to a constant. A lost message carries no information."""
    L = question.symbols
    if message is None or L == 1:
        return np.ones(len(question.code))
    hit = question.cells()[message]
    return hit if not flip else (1-flip)*hit+flip/(L-1)*(1-hit)


class _Posterior:
    def incumbent(self, tol=1e-12):
        """First arm within tol of the best mean. Unlabeled feedback makes exact ties common;
        a plain argmax would let rounding decide them."""
        m = self.mean()
        return int(np.argmax(m >= m.max()-tol))

    def value(self, batch, questions, readings, flip=0., incumbent=None):
        """Monte Carlo knowledge gradient of each question for one batch.

        The sum over messages is exact given the readings. Subtracting the incumbent's own
        posterior mean keeps every sample nonnegative and does not change the expectation.
        A tied incumbent changes the Monte Carlo error only.
        """
        p, M = self.table(batch, readings)                       # (f, placements), (f, placements, n)
        i0, out = self.incumbent() if incumbent is None else incumbent, []
        for q in questions:
            cells = q.cells()
            if flip and q.symbols > 1:
                cells = (1-flip)*cells+flip/(q.symbols-1)*(1-cells)
            S = np.einsum('sp,fpn->fsn', cells, M)
            out.append((S.max(-1)-S[..., i0]).sum(1).mean())
        return np.array(out)


class FinitePosterior(_Posterior):
    """Finite set of objective vectors. Nothing is assumed about their multisets, so the
    marginal likelihood of the readings is kept and not cancelled."""

    def __init__(self, profiles, noise, weights=None):
        self.profiles = np.asarray(profiles, float)
        self.noise = float(noise)
        w = np.ones(len(self.profiles)) if weights is None else np.asarray(weights, float)
        self.logw = np.log(w/w.sum())

    @property
    def size(self):
        return len(self.logw)

    def mean(self):
        return np.exp(self.logw)@self.profiles

    def _loglik(self, batch, y):
        x = self.profiles[:, np.asarray(batch)][:, orders(len(batch))]        # (h, placements, slots)
        return -.5*((y[:, None, None, :]-x[None])**2).sum(-1)/self.noise**2

    def table(self, batch, readings):
        a = self.logw[None, :, None]+self._loglik(batch, np.atleast_2d(readings))
        w = np.exp(a-logsumexp(a, axis=(1, 2), keepdims=True))
        return w.sum(1), np.einsum('fhp,hn->fpn', w, self.profiles)

    def fantasies(self, batch, count, rng):
        batch = np.asarray(batch)
        h = rng.choice(self.size, size=count, p=np.exp(self.logw))
        p = orders(len(batch))[rng.integers(len(orders(len(batch))), size=count)]
        return self.profiles[h[:, None], batch[p]]+self.noise*rng.normal(size=(count, len(batch)))

    def update(self, batch, y, question=None, message=None, flip=0., rng=None):
        ll = self._loglik(batch, np.atleast_2d(y))[0]
        if question is not None:
            with np.errstate(divide='ignore'):
                ll = ll+np.log(symbol_likelihood(question, message, flip))
        self.logw = self.logw+logsumexp(ll, axis=1)
        self.logw = self.logw-logsumexp(self.logw)

    def update_labelled(self, batch, y):
        x = self.profiles[:, np.asarray(batch)]
        self.logw = self.logw-.5*((np.asarray(y)-x)**2).sum(1)/self.noise**2
        self.logw = self.logw-logsumexp(self.logw)


class GaussianMixture(_Posterior):
    """Gaussian prior on the candidates. Each association history is one component and all
    components share a covariance. With 'cap' the histories become weighted particles."""

    def __init__(self, cov, noise, mean=None, cap=None):
        self.cov = np.array(cov, float)
        self.noise, self.cap = float(noise), cap
        n = len(self.cov)
        self.mu = np.zeros((1, n)) if mean is None else np.array(mean, float).reshape(1, n)
        self.logw = np.zeros(1)
        self.exact = True

    @property
    def size(self):
        return len(self.logw)

    def mean(self):
        return np.exp(self.logw)@self.mu

    def covariance(self):
        d = self.mu-self.mean()
        return self.cov+np.einsum('c,ci,cj->ij', np.exp(self.logw), d, d)

    def _gain(self, batch):
        batch = np.asarray(batch)
        V = self.cov[np.ix_(batch, batch)]+self.noise**2*np.eye(len(batch))
        return batch, V, np.linalg.solve(V, self.cov[batch]).T

    def _association(self, batch, readings):
        """Log weights (f, components, placements) and readings by member (f, placements, b)."""
        batch, V, K = self._gain(batch)
        inverse = orders(len(batch)).argsort(1)
        y = np.atleast_2d(readings)[:, inverse]
        root = np.linalg.inv(np.linalg.cholesky(V)).T
        d = (y[:, None]-self.mu[None, :, None, batch])@root
        return self.logw[None, :, None]-.5*(d*d).sum(-1), y, K, batch

    def table(self, batch, readings):
        a, y, K, batch = self._association(batch, readings)
        w = np.exp(a-logsumexp(a, axis=(1, 2), keepdims=True))
        p = w.sum(1)
        rest = self.mu-self.mu[:, batch]@K.T
        return p, np.einsum('fcp,cn->fpn', w, rest)+p[..., None]*(y@K.T)

    def fantasies(self, batch, count, rng):
        batch, V, _ = self._gain(batch)
        c = rng.choice(self.size, size=count, p=np.exp(self.logw))
        y = self.mu[c][:, batch]+rng.normal(size=(count, len(batch)))@np.linalg.cholesky(V).T
        p = orders(len(batch))[rng.integers(len(orders(len(batch))), size=count)]
        return np.take_along_axis(y, p, 1)

    def update(self, batch, y, question=None, message=None, flip=0., rng=None):
        a, by_member, K, batch = self._association(batch, y)
        a, by_member = a[0], by_member[0]
        if question is not None:
            with np.errstate(divide='ignore'):
                a = a+np.log(symbol_likelihood(question, message, flip))
        c, p = np.nonzero(np.isfinite(a))
        lw = a[c, p]-logsumexp(a[c, p])
        mu = self.mu[c]+(by_member[p]-self.mu[c][:, batch])@K.T
        self._condition(batch, K)
        self.mu, self.logw = mu, lw
        if self.cap and self.size > self.cap:
            self._resample(rng or np.random.default_rng(0))

    def update_labelled(self, batch, y):
        """Control: readings already sorted by member. Weights still change across histories."""
        batch, V, K = self._gain(batch)
        d = np.asarray(y, float)-self.mu[:, batch]
        lw = self.logw-.5*np.einsum('ci,ci->c', d, np.linalg.solve(V, d.T).T)
        self.mu = self.mu+d@K.T
        self.logw = lw-logsumexp(lw)
        self._condition(batch, K)

    def update_sum(self, batch, y):
        """Control: only the sum of the batch is kept. Linear in f, no branching."""
        h = np.zeros(len(self.cov))
        h[np.asarray(batch)] = 1/np.sqrt(len(batch))
        g = self.cov@h
        v = h@g+self.noise**2
        d = np.sum(y)/np.sqrt(len(batch))-self.mu@h
        lw = self.logw-.5*d*d/v
        self.mu = self.mu+d[:, None]*g/v
        self.logw = lw-logsumexp(lw)
        self.cov = self.cov-np.outer(g, g)/v

    def _condition(self, batch, K):
        C = self.cov-K@self.cov[batch]
        self.cov = (C+C.T)/2

    def _resample(self, rng):
        """Unbiased reduction: keep heavy histories, thin the light ones by stratified draws."""
        w = np.exp(self.logw)
        s = np.sort(w)[::-1]
        tail = np.cumsum(s[::-1])[::-1]
        keep = np.arange(self.cap)
        ok = s[keep]*(self.cap-keep) <= tail[keep]                # first index with s <= tail/(N-k)
        k = int(np.argmax(ok))
        c = tail[k]/(self.cap-k)
        heavy = np.flatnonzero(w > c)
        light = np.flatnonzero(w <= c)
        room = self.cap-len(heavy)
        cdf = np.cumsum(w[light])
        u = (np.arange(room)+rng.random(room))/room*cdf[-1]
        picked = light[np.minimum(np.searchsorted(cdf, u), len(light)-1)]
        idx = np.r_[heavy, picked]
        new = np.r_[w[heavy], np.full(room, cdf[-1]/room)]
        self.mu, self.logw = self.mu[idx], np.log(new/new.sum())
        self.exact = False
