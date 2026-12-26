"""python -B fases/fase4/pruebas.py [--axis PATH]"""
import inspect, itertools, math, os, pickle, sys, unittest
from pathlib import Path
import numpy as np
from scipy.stats import multivariate_normal, norm
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]/'src')]
import sinetiquetas as se

AXIS = os.environ.get('AXISFORGE')
X6 = np.linspace(0, 1, 6)[:, None]
P24 = (np.array([3, 1, -1, -3])/3)[se.orders(4)]


def brute_finite(profiles, weights, batch, y, noise, question, message, flip=0.):
    w = np.zeros(len(profiles))
    for h, f in enumerate(profiles):
        for p in itertools.permutations(range(len(batch))):
            like = math.prod(norm.pdf(y[k], f[batch[p[k]]], noise) for k in range(len(batch)))
            if message is not None:
                hit = question.answer(p) == message
                like *= (1-flip) if hit else flip/(question.symbols-1)
            w[h] += weights[h]*like
    return w/w.sum()


class Questions(unittest.TestCase):
    def test_costs_and_library(self):
        self.assertEqual([se.anonymous(4).bits, se.half_position(4, 0).bits, se.position(4, 1, 4).bits,
                          se.piecewise(4, 16).bits, se.full(4).bits], [0, 1, 2, 4, 5])
        self.assertEqual(len(se.library(4)), 1+4+6+4+1)
        self.assertEqual(se.joint_bits([se.full(4)]*5), 23)

    def test_piecewise_attains_law(self):
        for m, L, trace in ((4, 16, 7/3), (4, 8, 3/2), (5, 8, 6/5), (5, 13, 23/15)):
            for names in (range(m), np.random.default_rng(L).permutation(m)):
                q = se.piecewise(m, L, names)
                self.assertEqual(q.symbols, L)
                P = np.eye(m)[se.orders(m)]
                c = q.cells()
                n = c.sum(1)
                t = sum(k/len(P)*np.sum((np.tensordot(r, P, 1)/k-1/m)**2) for r, k in zip(c, n))
                self.assertAlmostEqual(t, trace, 12)

    def test_recorder_is_blind(self):
        self.assertEqual(list(inspect.signature(se.Recorder.emit).parameters), ['self', 'question', 'placement'])
        # Same seed, same placement, different magnitudes: the message cannot move.
        for q in se.library(4):
            a = se.Simulator([5., 1, 0, -9], .3, 7)
            b = se.Simulator([-9., 0, 5, 1], .3, 7)
            for _ in range(20):
                self.assertEqual(a.measure(range(4), q).message, b.measure(range(4), q).message)


class Isolation(unittest.TestCase):
    def test_policy_side_never_holds_truth(self):
        truth = [.123456789, -1.5, 2.25, .75]
        with se.IsolatedLab(truth, .5, 11) as lab:
            q = se.full(4)
            seen = [lab.measure((0, 1, 2, 3), q) for _ in range(3)]
            local = se.Simulator(truth, .5, 11)
            for o in seen:
                r = local.measure((0, 1, 2, 3), q)
                np.testing.assert_array_equal(o.values, r.values)
                self.assertEqual(o.message, r.message)
            self.assertNotIn('truth', ' '.join(vars(lab)))
            self.assertEqual(lab._process._args, ())
            self.assertNotIn(pickle.dumps(.123456789)[3:-1], pickle.dumps(seen))
            with self.assertRaises(RuntimeError):
                lab.measure((0, 0, 1, 2), q)

    def test_ledger(self):
        post = se.FinitePosterior(P24, 2.)
        plan = se.Planner([(0, 1, 2, 3)], fantasies=16)
        for budget in (0, 3, 7, 24):
            post = se.FinitePosterior(P24, 2.)
            book = se.run(se.Simulator(P24[3], 2., budget), post, plan, 10, np.random.default_rng(1), budget)
            self.assertLessEqual(book.message_bits, budget)
            self.assertEqual(book.message_bits, sum(r['bits'] for r in book.rows))
            self.assertEqual(book.readings, 40)
            self.assertTrue(book.verify())
        book.rows[2]['question'] += '*'
        self.assertFalse(book.verify())


class Finite(unittest.TestCase):
    # Unknown multiset: different scales, repeated values, and one asymmetric profile.
    base = [(1, 1/3, -1/3, -1), (.5, .5, -.5, -.5), (2, 0, 0, -1), (0, 0, 0, .4)]
    bank = np.array(sorted({p for b in base for p in itertools.permutations(b)}))

    def test_brute_force(self):
        rng = np.random.default_rng(3)
        for q in (se.anonymous(3), se.half_position(3, 1), se.relative_order(3, 0, 2), se.full(3)):
            for flip in (0., .15):
                w = rng.dirichlet(np.ones(len(self.bank)))
                post = se.FinitePosterior(self.bank, .8, w)
                y, batch = rng.normal(size=3), (3, 0, 2)
                s = None if q.symbols == 1 else int(rng.integers(q.symbols))
                post.update(batch, y, q, s, flip)
                np.testing.assert_allclose(np.exp(post.logw),
                                           brute_finite(self.bank, w, batch, y, .8, q, s, flip), atol=1e-13)

    def test_shortcut_of_page_23_fails_here(self):
        """softmax(y.h) drops |h|^2, which is only constant when the multiset is known."""
        y, q = np.array([1.4, .2, -.3, -1.]), se.half_position(4, 0)
        post = se.FinitePosterior(self.bank, 1.)
        post.update(range(4), y, q, 0)
        e = np.exp(self.bank[:, se.orders(4)]@y)@q.cells()[0]
        self.assertGreater(np.abs(np.exp(post.logw)-e/e.sum()).max(), .01)
        same = se.FinitePosterior(P24, 1.)
        same.update(range(4), y, q, 0)
        e = np.exp(P24[:, se.orders(4)]@y)@q.cells()[0]
        np.testing.assert_allclose(np.exp(same.logw), e/e.sum(), atol=1e-13)

    def test_matches_reference_table(self):
        from bit_bo import prob_plus, BOOK
        y = np.random.default_rng(8).normal(size=(1, 4))
        ref = prob_plus(y, .5, BOOK)[0]
        ask = [se.half_position(4, i) for i in range(4)]+[se.relative_order(4, i, j)
                                                        for i, j in itertools.combinations(range(4), 2)]
        for q, row in zip(ask, ref):
            post = se.FinitePosterior(P24, 2.)                   # noise 2 is delta 1/2
            yes = q.code[0]                                      # identity: arm 0 first, i before j
            if q.name.startswith('position'):
                yes = q.answer([int(q.name[-2]), *[a for a in range(4) if a != int(q.name[-2])]])
            post.update(range(4), y[0]*2, q, yes)
            np.testing.assert_allclose(np.exp(post.logw), row/row.sum(), atol=1e-13)

    def test_renaming(self):
        rng = np.random.default_rng(5)
        new = rng.permutation(4)                                 # new[a] is the new name of a
        for q, r in ((se.half_position(3, 1), None), (se.relative_order(3, 2, 0), None)):
            y = rng.normal(size=3)
            a, b = se.FinitePosterior(self.bank, 1.), se.FinitePosterior(self.bank[:, new.argsort()], 1.)
            a.update((0, 2, 3), y, q, 1)
            b.update(new[[0, 2, 3]], y, q, 1)
            np.testing.assert_allclose(a.logw, b.logw, atol=1e-13)
            np.testing.assert_allclose(a.mean(), b.mean()[new], atol=1e-13)

    def test_sign_of_bit(self):
        q = se.relative_order(4, 0, 3)
        r = se.Question('negated', 4, tuple(1-c for c in q.code))
        y = np.array([1., .1, -.4, -.9])
        a, b, c = (se.FinitePosterior(P24, 1.) for _ in range(3))
        a.update(range(4), y, q, 0)
        b.update(range(4), y, r, 1)
        c.update(range(4), y, q, 1)
        np.testing.assert_allclose(a.logw, b.logw, atol=1e-13)
        self.assertGreater(np.abs(a.mean()-c.mean()).max(), .05)

    def test_lost_and_sorted(self):
        q, y = se.half_position(4, 0), np.array([.3, 1.1, -.2, .7])
        a, b, c = (se.FinitePosterior(self.bank, 1.) for _ in range(3))
        a.update(range(4), y, q, None)
        b.update(range(4), np.sort(y))
        np.testing.assert_allclose(a.logw, b.logw, atol=1e-13)
        # Flips at rate 1/2 make a balanced bit worthless; the update must agree.
        c.update(range(4), y, q, 1, flip=.5)
        np.testing.assert_allclose(a.logw, c.logw, atol=1e-13)
        for kw in (dict(erase=1.), dict(erase=.5), dict(sort_values=True)):
            post = se.FinitePosterior(self.bank, 1.)
            book = se.run(se.Simulator(self.bank[4], 1., 2, **kw), post, se.Planner([range(4)], 8), 5,
                          np.random.default_rng(0), 9)
            self.assertAlmostEqual(np.exp(post.logw).sum(), 1, 12)
            self.assertLessEqual(book.message_bits, 9)


class Gaussian(unittest.TestCase):
    K = se.matern52(X6)

    def test_one_step_brute_force(self):
        rng = np.random.default_rng(9)
        batch, y = (4, 1, 2), rng.normal(size=3)
        for q in (se.anonymous(3), se.relative_order(3, 0, 1), se.position(3, 2, 3), se.full(3)):
            s = None if q.symbols == 1 else 1
            post = se.GaussianMixture(self.K, .55)
            post.update(batch, y, q, s)
            w, m = [], []
            for p in itertools.permutations(range(3)):
                if s is None or q.answer(p) == s:
                    ix = [batch[a] for a in p]
                    V = self.K[np.ix_(ix, ix)]+.55**2*np.eye(3)
                    w.append(multivariate_normal(np.zeros(3), V).pdf(y))
                    m.append(self.K[:, ix]@np.linalg.solve(V, y))
            np.testing.assert_allclose(post.mean(), np.average(m, axis=0, weights=w), atol=1e-12)
            self.assertAlmostEqual(np.exp(post.logw).sum(), 1, 13)
            self.assertEqual(post.size, len(w))

    def test_value_equals_explicit_updates(self):
        rng = np.random.default_rng(10)
        post = se.GaussianMixture(self.K, .55)
        post.update((0, 2, 5), rng.normal(size=3), se.half_position(3, 0), 1)
        Y, batch = post.fantasies((1, 2, 4), 5, rng), (1, 2, 4)
        i0 = post.mean().argmax()
        for flip in (0., .1):
            qs = [se.anonymous(3), se.relative_order(3, 0, 2), se.full(3)]
            got = post.value(batch, qs, Y, flip)
            for g, q in zip(got, qs):
                total = 0.
                for y in Y:
                    a, *_ = post._association(batch, y)
                    a = np.exp(a[0]-a.max())
                    for s in range(q.symbols):
                        like = se.posterior.symbol_likelihood(q, s if q.symbols > 1 else None, flip)
                        new = pickle.loads(pickle.dumps(post))
                        new.update(batch, y, q, s if q.symbols > 1 else None, flip)
                        total += (a@like).sum()/a.sum()*(new.mean().max()-new.mean()[i0])
                self.assertAlmostEqual(g, total/len(Y), 11)
                self.assertGreaterEqual(g, 0)

    def test_labelled_against_exact_gp(self):
        rng, post, ix, obs = np.random.default_rng(12), se.GaussianMixture(self.K, .55), [], []
        for batch in ((0, 3), (3, 5), (1, 2)):
            y = rng.normal(size=2)
            post.update_labelled(batch, y)
            ix += batch
            obs += y.tolist()
        if AXIS:
            src = se.axisforge_source(AXIS)
            gp = src.ExactGP(src.StationaryKernel(length_scale=.24, kind='matern52'), noise_variance=.55**2,
                             jitter=0).fit(X6[ix], np.array(obs))
            m, C = gp.predict_joint(X6)
        else:
            V = self.K[np.ix_(ix, ix)]+.55**2*np.eye(6)
            m, C = self.K[:, ix]@np.linalg.solve(V, obs), self.K-self.K[:, ix]@np.linalg.solve(V, self.K[ix])
        np.testing.assert_allclose(post.mean(), m, atol=1e-13)
        np.testing.assert_allclose(post.cov, C, atol=1e-13)
        self.assertEqual(post.size, 1)

    def test_full_message_equals_labels(self):
        rng = np.random.default_rng(13)
        truth = rng.normal(size=6)
        a, b = se.GaussianMixture(self.K, .55), se.GaussianMixture(self.K, .55)
        lab, q = se.Simulator(truth, .55, 4), se.full(4)
        for batch in ((0, 1, 2, 3), (2, 3, 4, 5)):
            o = lab.measure(batch, q)
            a.update(batch, o.values, q, o.message)
            b.update_labelled(batch, o.values[se.orders(4)[o.message].argsort()])
        np.testing.assert_allclose(a.mean(), b.mean(), atol=1e-12)

    def test_reproduces_pilot(self):
        """Same random numbers as src/pilot.py: scores, actions and losses of 24 histories, and
        the first decision shared by the pair and its sum.

        After the first pair both members can have the same posterior mean. The pilot breaks that
        tie by rounding, and the rounding even depends on how many histories are vectorized
        together, so its incumbent is read from its own run of 384; the rest is computed here."""
        import json
        sys.path.insert(0, str(HERE.parents[1]/'src'))
        import gaussian as pilot
        ref = json.loads((HERE.parents[1]/'results/pilot.json').read_text())
        r, f, T, pairs = 384, 64, 6, ref['pairs']
        rng = np.random.default_rng(ref['seed'])
        values, noise = rng.standard_normal((r, 6)), rng.standard_normal((T, r, 2))
        u, z = rng.random((T, r, f)), rng.standard_normal((T, r, f, 2))
        truth = values@np.linalg.cholesky(self.K).T
        q, scores, best = [se.anonymous(2)], {}, {}
        for kind in ('bag', 'sum'):
            state = pilot.start(pilot.prior(), r)
            for t in range(T):
                best[kind, t] = pilot.posterior(state).argmax(1)
                a, scores[kind, t] = pilot.choose(state, kind, u[t], z[t])
                y = np.take_along_axis(truth, pilot.PAIRS[a], 1)+.55*noise[t]
                state = pilot.update(state, pilot.PAIRS[a], y, kind)
        for h in range(24):
            for kind in ('bag', 'sum'):
                post, want = se.GaussianMixture(self.K, .55), ref['cases']['matched']['runs'][kind+'_kg']
                for t in range(T):
                    score, i0 = [], int(best[kind, t][h])
                    self.assertGreaterEqual(post.mean()[i0], post.mean().max()-1e-12)
                    for e in pairs:
                        c = np.minimum((u[t, h][:, None] > np.cumsum(np.exp(post.logw))).sum(1), post.size-1)
                        _, V, _ = post._gain(e)
                        y = post.mu[c][:, e]+z[t, h]@np.linalg.cholesky(V).T
                        if kind == 'bag':
                            score.append(post.value(e, q, y, incumbent=i0)[0])
                        else:                                    # Gaussian branch, closed update
                            g = post.cov[:, e].sum(1)/np.sqrt(2)
                            v = V.sum()/2
                            m = post.mu[0]+((y-post.mu[0][e]).sum(1)/np.sqrt(2))[:, None]*g/v
                            score.append((m.max(1)-m[:, i0]).mean())
                    a = int(np.argmax(np.array(score) >= max(score)-1e-12))
                    self.assertEqual(a, want['actions'][h][t])
                    np.testing.assert_allclose(score, scores[kind, t][h], rtol=0, atol=1e-12)
                    y = truth[h, pairs[a]]+.55*noise[t, h]
                    if kind == 'bag':
                        post.update(pairs[a], np.sort(y))
                        # The pilot lists components by placement first; its uniforms index them.
                        i = np.arange(post.size).reshape(-1, 2).T.ravel()
                        post.mu, post.logw = post.mu[i], post.logw[i]
                    else:
                        post.update_sum(pairs[a], y)
                    m = post.mean()
                    pick = int(np.argmax(m >= m.max()-1e-12))
                    self.assertAlmostEqual(truth[h].max()-truth[h, pick], want['regret'][h][t], 12)
            for k in ('actions', 'regret'):
                self.assertEqual(ref['cases']['matched']['runs']['bag_kg'][k][h][0],
                                 ref['cases']['matched']['runs']['sum_kg'][k][h][0])

    def test_particles(self):
        rng, err = np.random.default_rng(14), []
        for cap in (24, 1000):
            e = []
            for h in range(12):
                g = np.random.default_rng(h)
                lab = se.Simulator(np.linalg.cholesky(self.K)@g.normal(size=6), .55, h)
                exact, part = se.GaussianMixture(self.K, .55), se.GaussianMixture(self.K, .55, cap=cap)
                for batch in ((0, 1, 2, 3), (2, 3, 4, 5), (0, 2, 4, 5)):
                    q = se.half_position(4, 0)
                    o = lab.measure(batch, q)
                    exact.update(batch, o.values, q, o.message)
                    part.update(batch, o.values, q, o.message, rng=rng)
                    self.assertAlmostEqual(np.exp(part.logw).sum(), 1, 12)
                self.assertLessEqual(part.size, cap)
                self.assertTrue(exact.exact and not part.exact)
                e.append(np.abs(exact.mean()-part.mean()).max())
            err.append(np.mean(e))
        self.assertLess(err[1], .05)
        self.assertLess(err[1], err[0])


class Policy(unittest.TestCase):
    def test_free_labels_are_chosen(self):
        post = se.FinitePosterior(P24, 2.)
        _, q, info = se.Planner([range(4)], 128).choose(post, np.random.default_rng(0))
        self.assertEqual(q.name, 'full')
        self.assertGreater(info['gain'], 0)

    def test_expensive_bits_are_not(self):
        bank = np.array([[1., 0, 0, 0], [0, 1., 0, 0], [0, 0, 2., 0], [0, 0, 0, 2.]])
        menu = [(0, 1, 2, 3), (0, 2), (1, 3), (0, 1)]
        rng = np.random.default_rng(1)
        cheap = se.Planner(menu, 256, 'rate', se.Costs(1, 0)).choose(se.FinitePosterior(bank, 1.), rng)[1]
        dear = se.Planner(menu, 256, 'rate', se.Costs(1, 1e3)).choose(se.FinitePosterior(bank, 1.), rng)[1]
        self.assertGreater(cheap.bits, 0)
        self.assertEqual(dear.bits, 0)

    def test_anonymous_batches_teach_nothing_when_multiset_is_known(self):
        post = se.FinitePosterior(P24, 2.)
        y = post.fantasies(range(4), 64, np.random.default_rng(2))
        self.assertLess(post.value(range(4), [se.anonymous(4)], y)[0], 1e-14)


if __name__ == '__main__':
    if '--axis' in sys.argv:
        i = sys.argv.index('--axis')
        AXIS = sys.argv[i+1]
        del sys.argv[i:i+2]
    unittest.main(verbosity=2)
