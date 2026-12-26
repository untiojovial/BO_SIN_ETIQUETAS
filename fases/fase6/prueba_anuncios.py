"""python -B fases/fase6/prueba_anuncios.py"""
from itertools import product
from math import lgamma, exp, log
from pathlib import Path
import sys, unittest
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anuncios as a


class Tests(unittest.TestCase):
    def test_planes(self):
        """Every pair of ads shares a label exactly once per cycle."""
        for K in (3, 11):
            T = a.planes(K)
            self.assertEqual(T.shape, (K+1, K*K))
            for row in T:
                self.assertEqual(set(np.bincount(row)), {K})
            together = sum((row[:, None] == row[None]).astype(int) for row in T)
            self.assertTrue((together[~np.eye(K*K, dtype=bool)] == 1).all())

    def test_gibbs_against_enumeration(self):
        """Two rounds, four ads, two labels: sum over every split of every total."""
        shape, w = 2.5, 3.
        groups, totals = [(0, 1), (2, 3), (0, 2), (1, 3)], [9, 4, 7, 5]
        num, den = np.zeros(4), 0.
        for cut in product(*(range(y+1) for y in totals)):
            c, lp = np.zeros(4), 0.
            for (i, j), y, k in zip(groups, totals, cut):
                c[i] += k
                c[j] += y-k
                lp -= lgamma(k+1)+lgamma(y-k+1)
            lp += sum(lgamma(shape+x)-(shape+x)*log(shape+2*w) for x in c)
            den += exp(lp)
            num += exp(lp)*(shape+c)/(shape+2*w)
        B = 64
        shared = [(np.tile(np.array(groups), (B, 1, 1)), np.full((B, 4, 2), w), np.tile(totals, (B, 1)))]
        got = a.decode(np.zeros((B, 4)), np.full((B, 4), 2*w), shared, shape, np.random.default_rng(3), 100, 900)
        self.assertLess(np.abs(got.mean(0)-num/den).max(), .01)

    def test_single_member_is_conjugate(self):
        rng = np.random.default_rng(1)
        y, B, m = rng.poisson(20, (5, 6)), 5, 6
        shared = [(np.tile(np.arange(m)[:, None], (B, 1, 1)), np.full((B, m, 1), 18.), y)]
        got = a.decode(np.zeros((B, m)), np.full((B, m), 18.), shared, 4., rng, 0, 3)
        self.assertTrue(np.allclose(got, (4+y)/(4+18.)))

    def test_linear_mean_and_draw(self):
        """The sparse estimator equals the dense formula, and draws centre on it."""
        rng, m, shape = np.random.default_rng(2), 9, 6.
        T, B = a.planes(3), 400
        shared, history = [], []
        for t in range(3):
            mem = a.members_of(np.tile(T[t], (B, 1)), 3)
            y = np.tile(rng.poisson(30, 3), (B, 1))
            shared.append((mem, np.full(mem.shape, 10.), y))
            H = np.zeros((B, 3, m))
            np.put_along_axis(H, mem, 10., 2)
            history.append((H, y))
        H, y = np.concatenate([h[0] for h, _ in history]), np.concatenate([v[0] for _, v in history])
        want = 1+H.T@np.linalg.solve(H@H.T/shape+np.diag(H.sum(1)), y-H.sum(1))/shape
        self.assertTrue(np.allclose(a.linear_mean(shared, m, shape)[0], want))
        draws = 1+a.linear_draw(history, m, B, shape, None, rng)
        self.assertLess(np.abs(draws.mean(0)-want).max(), 5*draws.std(0).max()/B**.5)

    def test_demand_against_importance_sampling(self):
        """Three ads, two rounds with their own demand: prior draws weighted by the likelihood."""
        rng, shape, d, w = np.random.default_rng(6), 4., 9., 5.
        groups, totals = [[(0, 1), (2, 2)], [(0, 2), (1, 1)]], np.array([[14, 3], [6, 9]])
        x, e = rng.standard_gamma(shape, (2_000_000, 3))/shape, rng.standard_gamma(d, (2_000_000, 2))/d
        lw = 0
        for t in range(2):
            for g, y in zip(groups[t], totals[t]):
                mu = e[:, t]*w*x[:, sorted(set(g))].sum(1)
                lw = lw+y*np.log(mu)-mu
        q = np.exp(lw-lw.max())
        want, B = (q[:, None]*x).sum(0)/q.sum(), 64
        shared = []
        for t in range(2):
            weight = np.array([[w, w if g[0] != g[1] else 0.] for g in groups[t]])
            shared.append((np.tile(np.array(groups[t]), (B, 1, 1)), np.tile(weight, (B, 1, 1)), np.tile(totals[t], (B, 1))))
        got = a.decode_demand(shared, 3, shape, d, np.random.default_rng(7), 200, 1800)
        self.assertLess(np.abs(got.mean(0)-want).max(), .012)

    def test_against_a_separate_simulation(self):
        """Full labels and rotating single ads, rewritten here without the engine."""
        rng, K, T, V, sh = np.random.default_rng(4), 11, 22, 550., 1/.09
        mine = {'cuatro_cifras': [], 'sueltos_rotan': []}
        for _ in range(4000):
            x = rng.standard_gamma(sh, K*K)/sh
            for k in mine:                                          # both end with 100 expected conversions per ad
                y = rng.poisson(100*x)
                mine[k].append(1-x[y.argmax()]/x.max())
        c = dict(a.BASE, policies=tuple(mine), histories=500)
        c.pop('seeds', None)
        rows = [a.block(s, c)['loss'] for s in range(100, 108)]
        for k in mine:
            got, want = np.mean([r[k] for r in rows]), np.mean(mine[k])
            self.assertLess(abs(got-want), 4*np.std(mine[k])*(2/4000)**.5, k)


if __name__ == '__main__':
    unittest.main()
