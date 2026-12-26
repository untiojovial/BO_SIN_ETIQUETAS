"""Checks of the engine with the seeds that were already public. No new seed is drawn here."""
from pathlib import Path
import json, sys, unittest
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/'fase4')]
import motor as mo
from sinetiquetas import FinitePosterior
from sinetiquetas.questions import _index


class Reference:
    """The random numbers of src/bit_bo.py::run in its own order."""

    def __init__(self, seed, n=128, T=24, f=64):
        rng = np.random.default_rng(seed)
        idx = _index(4)
        self.world = rng.integers(24, size=n)                    # profile = base[ORDER[world]]
        self.pair = np.random.default_rng(seed+300000).integers(6, size=n)
        self.phase, self.wires = np.zeros(n), np.ones((T, n, 5))
        self.noise, self.mask = np.empty((T, n, 4)), np.empty((T, n), int)
        self.codes, fw, fn = np.zeros((T, 24), int), [], []
        for t in range(T):
            fw.append(rng.integers(24, size=f))
            fn.append(rng.normal(size=(f, 4)))
            self.codes[t, rng.permutation(24)[:12]] = 1
            self.mask[t] = rng.integers(24, size=n)
            self.noise[t] = rng.normal(size=(n, 4))
        self.fan_world, self.fan_noise = np.array(fw), np.array(fn)
        self.fan_mask = np.full((T, f), idx[0, 1, 2, 3])


class Engine(unittest.TestCase):
    def test_reproduces_published_blocks(self):
        ref = json.loads((HERE.parents[1]/'results/blocks.json').read_text())['blocks']
        names = dict(ninguna='none', bit_azar='random_bit', parejas='cycle_pairs', rotacion='pointer',
                     KG='KG', rafaga='burst', pack16='pack16', completas='labels')
        profiles = np.array([1, 1/3, -1/3, -1])[mo.ORDER]
        e = mo.Engine(profiles)
        for seed in (721000, 721017, 721039):
            out = e.run(Reference(seed), list(names))
            for mine, theirs in names.items():
                want = ref[str(seed)][theirs]
                np.testing.assert_allclose(out['loss'][mine][-1], want['losses'], atol=1e-9)
                self.assertEqual(int(out['hit'][mine][-1].sum()), want['hits'])

    def test_matches_component(self):
        """One history followed by the slow component: posterior means and question values."""
        for P, w in ((mo.KNOWN, None), mo.unknown_multiset()):
            for flip, aware in ((0., True), (.15, True), (.15, False)):
                e = mo.Engine(P, w, .5, flip, aware)
                n, T = 6, 24
                s = mo.Streams(5, n, T, 8, e.w0)
                out = e.run(s)
                for h in range(n):
                    post = FinitePosterior(.5*e.profiles, 1., e.w0)
                    for t in range(T):
                        a = out['actions'][t][h]
                        q = mo.ONE_BIT[a]
                        msg = q.code[s.mask[t, h]] ^ int(s.wires[t, h, 0] < flip)
                        y = .5*e.profiles[s.world[h]][mo.ORDER[s.mask[t, h]]]+s.noise[t, h]
                        post.update(range(4), y, q, msg, flip if aware else 0.)
                    m = post.mean()/.5
                    got = e.profiles[s.world[h]][int(np.argmax(m >= m.max()-1e-12))]
                    self.assertAlmostEqual(e.profiles[s.world[h]].max()-got, out['loss']['KG'][-1][h], 12)

    def test_value_is_brute_force(self):
        """Reweighted fantasies equal the posterior value computed by the component."""
        rng = np.random.default_rng(4)
        P, w0 = mo.unknown_multiset()
        e = mo.Engine(P, w0)
        w = rng.dirichlet(np.ones(len(P)), size=2)
        y = .5*P[rng.choice(len(P), size=5, p=w0)]+rng.normal(size=(5, 4))
        got = e.value(w, e.likelihood(y), 'presupuesto')
        for h in range(2):
            post = FinitePosterior(.5*P, 1., w[h])
            total = np.zeros(len(mo.LIBRARY))
            for v in y:
                def evidence(prior):
                    return prior@np.exp(-.5*((v-.5*P[:, mo.ORDER])**2).sum(-1)).mean(1)
                total += post.value(range(4), mo.LIBRARY, v)*evidence(w[h])/evidence(w0)/.5
            # A tie in the incumbent changes the control variate; the weights are generic here.
            np.testing.assert_allclose(got[h], total/5, atol=1e-12)

    def test_budgets(self):
        e = mo.Engine(mo.KNOWN)
        out = e.run(mo.Streams(6, 64, 24, 16, e.w0))['bits']
        for p, b in dict(ninguna=0, bit_azar=24, parejas=24, rotacion=24, KG=24, rafaga=24, pack16=24,
                         conjunta=24, completas=120).items():
            self.assertTrue((out[p] == b).all(), p)
        self.assertTrue((out['presupuesto'] <= 24).all())
        self.assertTrue(set(np.unique(out['ocasional'])) <= {20, 25})
        self.assertLess(abs(out['ocasional'].mean()-24), 1)

    def test_channel(self):
        for q in (mo.ONE_BIT[0], mo.PACK16[2], mo.FULL):
            np.testing.assert_allclose(mo.channel(q, .15).sum(0), 1)
        # Average local information of the 16-symbol message over the public pair: 7/9.
        def info(q):
            c = mo.cells(q).astype(float)
            occ = np.eye(4)[mo.ORDER].transpose(0, 2, 1)         # member x slot
            cent = np.einsum('sv,vik->sik', c, occ)
            size = c.sum(1)
            cent = cent/size[:, None, None]-.25
            return np.einsum('s,sik,sjk->ij', size/24, cent, cent)
        G = np.mean([info(q) for q in mo.PACK16], axis=0)
        np.testing.assert_allclose(G, 7/9*(np.eye(4)-.25), atol=1e-12)


if __name__ == '__main__':
    unittest.main(verbosity=2)
