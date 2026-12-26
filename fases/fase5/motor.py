"""Vectorized engine for fixed batches of four and a finite prior.

Every policy sees the same truths, noises, placements and channel errors. The recorder is a
table indexed by the placement: nothing derived from a reading reaches it. Six independent
random streams feed one block, see 'Streams'.
"""
from itertools import combinations
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'fase4'))
from sinetiquetas import full, half_position, position, relative_order
from sinetiquetas.questions import _make, orders

M = 4
ORDER = orders(M)                                   # slot k holds member ORDER[v, k]
PAIRS = list(combinations(range(M), 2))
ONE_BIT = [half_position(M, i) for i in range(M)]+[relative_order(M, i, j) for i, j in PAIRS]


def sixteen(pair):
    """PDF, p. 27. Placements that differ by swapping the two names of a public pair are merged
    when the names occupy one of the first four slot pairs. Eight double cells, eight single."""
    a, b = pair
    symbols = []
    for p in ORDER.tolist():
        where = tuple(sorted((p.index(a), p.index(b))))
        symbols.append(tuple(-1 if x in pair and where in PAIRS[:4] else x for x in p))
    return _make(f'sixteen{pair}', M, symbols)


PACK16 = [sixteen(p) for p in PAIRS]
FULL = full(M)
LIBRARY = ONE_BIT+[position(M, i, M) for i in range(M)]+PACK16+[FULL]
CALENDAR = {'KG': 4, 'presupuesto': 5}              # ceil(log2 10), ceil(log2 21)

POLICIES = ['ninguna', 'bit_azar', 'parejas', 'rotacion', 'KG', 'rafaga', 'pack16', 'ocasional',
            'presupuesto', 'conjunta', 'completas']


def cells(q):
    return np.array(q.code)[None] == np.arange(q.symbols)[:, None]


def channel(q, flip):
    """Pr(received word | placement). Each wire flips independently."""
    b = max(q.bits, 0)
    words, sent = np.arange(2**b), np.array(q.code)
    h = np.array([[bin(r ^ s).count('1') for s in sent] for r in words])
    return flip**h*(1-flip)**(b-h) if b else np.ones((1, len(sent)))


class Streams:
    """Random numbers of one block. Children: profiles, noise, placements, public questions,
    fantasies, channel errors."""

    def __init__(self, seed, n, T, f, weights):
        kids = [np.random.default_rng(s) for s in np.random.SeedSequence(seed).spawn(6)]
        H = len(weights)
        self.world = kids[0].choice(H, size=n, p=weights)
        self.noise = kids[1].normal(size=(T, n, M))
        self.mask = kids[2].integers(24, size=(T, n))
        self.codes = np.zeros((T, 24), int)
        for t in range(T):
            self.codes[t, kids[3].permutation(24)[:12]] = 1
        self.pair = kids[3].integers(6, size=n)
        self.phase = kids[3].random(n)
        self.fan_world = kids[4].choice(H, size=(T, f), p=weights)
        self.fan_mask = kids[4].integers(24, size=(T, f))
        self.fan_noise = kids[4].normal(size=(T, f, M))
        self.wires = kids[5].random((T, n, 5))


class Engine:
    def __init__(self, profiles, weights=None, delta=.5, flip=0., aware=True):
        self.profiles = np.asarray(profiles, float)
        H = len(self.profiles)
        self.w0 = np.full(H, 1/H) if weights is None else np.asarray(weights, float)
        self.delta, self.flip, self.aware = delta, flip, aware
        x = delta*self.profiles[:, ORDER]                        # (H, placements, slots)
        self.x, self.half = x.reshape(-1, M).T, .5*(x*x).sum(-1)
        believed = flip if aware else 0.
        self.menus = {name: [channel(q, believed) if believed else cells(q).astype(float) for q in qs]
                      for name, qs in dict(KG=ONE_BIT, presupuesto=LIBRARY).items()}

    def likelihood(self, y):
        """Pr(readings, placement | profile) up to a factor shared by the row."""
        a = (y@self.x).reshape(len(y), len(self.profiles), 24)-self.half
        return np.exp(a-a.max((1, 2), keepdims=True))

    def value(self, w, lik, name):
        """Knowledge gradient of each question, fantasies shared by all histories.

        Fantasies come from the prior predictive and are reweighted, so the same table serves
        every posterior. With a known multiset the weights are identically one.
        """
        base = np.einsum('h,fhv->f', self.w0, lik)
        q = lik/base[:, None, None]
        now = w@self.profiles
        inc = (now >= now.max(1, keepdims=True)-1e-12).argmax(1)
        first = np.cumsum([0]+[len(c) for c in self.menus[name]])
        A = np.einsum('fhv,sv->hsf', q, np.concatenate(self.menus[name]), optimize=True)
        arms = [((w*self.profiles[:, i])@A.reshape(len(A), -1)).reshape(len(w), *A.shape[1:]) for i in range(M)]
        gain = arms[0].copy()
        for x in arms[1:]:
            np.maximum(gain, x, out=gain)
        for i, x in enumerate(arms):
            gain[inc == i] -= x[inc == i]
        gain = gain.mean(2)
        return np.add.reduceat(gain, first[:-1], axis=1)

    @staticmethod
    def pick(g, t):
        """Ties within 1e-12 rotate with the round. Frozen convention of the pilot."""
        k = g.shape[1]
        near = g >= g.max(1, keepdims=True)-1e-12
        return (np.roll(near, -(t % k), axis=1).argmax(1)+t % k) % k

    def receive(self, code, bits, mask, wires):
        """Send the symbol of the true placement through the wires. Rows are histories."""
        sent = code[np.arange(len(mask)), mask]
        for b in range(5):
            sent = sent ^ (((wires[:, b] < self.flip) & (b < bits)).astype(int) << b)
        return sent

    def compatible(self, code, bits, symbols, word):
        """Pr(received word | placement) as the decoder believes it."""
        if self.flip and self.aware:
            x = code ^ word[:, None]
            h = sum((x >> b) & 1 for b in range(5))
            return self.flip**h*(1-self.flip)**(np.asarray(bits)[:, None]-h)
        hit = (code == word[:, None]).astype(float)
        hit[word >= symbols] = 1.                                # impossible word: ignored
        return hit

    def run(self, s, policies=POLICIES, budget=24):
        """s: Streams. Returns losses (policy -> T x n), hits, message bits and KG actions."""
        T, n = s.mask.shape
        rows, truth = np.arange(n), self.profiles[s.world]
        best = truth.max(1)
        W = {p: np.tile(self.w0, (n, 1)) for p in policies}
        spent = {p: np.zeros(n, int) for p in policies}
        loss, hit, actions = {p: [] for p in policies}, {p: [] for p in policies}, []
        one, lib = (np.array([q.code for q in qs]) for qs in (ONE_BIT, LIBRARY))
        lib_bits, lib_sym = (np.array([getattr(q, k) for q in LIBRARY]) for k in ('bits', 'symbols'))
        pack, everything = np.array([q.code for q in PACK16]), np.tile(FULL.code, (n, 1))
        for t in range(T):
            fan = self.delta*np.take_along_axis(self.profiles[s.fan_world[t]], ORDER[s.fan_mask[t]], 1)
            fan = self.likelihood(fan+s.fan_noise[t])
            chosen = {}
            if 'KG' in policies:
                a = self.pick(self.value(W['KG'], fan, 'KG'), t)
                actions.append(a)
                chosen['KG'] = (one[a], np.ones(n, int), np.full(n, 2))
            if 'presupuesto' in policies and (left := budget-spent['presupuesto']).any():
                live = left > 0
                g = np.full((n, len(LIBRARY)), -1.)
                g[live] = self.value(W['presupuesto'][live], fan, 'presupuesto')/lib_bits
                g[lib_bits[None] > left[:, None]] = -1.
                a, send = self.pick(g, t), g.max(1) > 1e-12
                chosen['presupuesto'] = (np.where(send[:, None], lib[a], 0), np.where(send, lib_bits[a], 0),
                                         np.where(send, lib_sym[a], 1))
            public = {'bit_azar': np.tile(s.codes[t], (n, 1)), 'parejas': np.tile(one[4+t % 6], (n, 1)),
                      'rotacion': np.tile(one[t % 4], (n, 1))}
            for p, code in public.items():
                chosen[p] = (code, np.ones(n, int), np.full(n, 2))
            whole = lambda on: (np.where(on[:, None], everything, 0), 5*on, np.where(on, 24, 1))
            chosen['completas'] = whole(np.ones(n, bool))
            block = t in (0, 5, 10, 15)
            chosen['rafaga'] = public_bit(one, t-20, n) if t >= 20 else whole(np.full(n, block))
            chosen['pack16'] = (pack[s.pair], np.full(n, 4), np.full(n, 16)) if t == 23 else whole(np.full(n, block))
            chosen['ocasional'] = whole(np.floor(.2*(t+1)+s.phase) > np.floor(.2*t+s.phase))
            # Five buffered placements fit in 23 bits, one bit is left. Accounted at the end.
            chosen['conjunta'] = public_bit(one, 0, n) if t == 23 else whole(np.full(n, t in (0, 5, 10, 15, 20)))

            # ---- measurement: the recorder reads the placement, then the values exist ----
            y = self.delta*np.take_along_axis(truth, ORDER[s.mask[t]], 1)+s.noise[t]
            lik = self.likelihood(y)
            for p in policies:
                if p in chosen:
                    code, bits, symbols = chosen[p]
                    word = self.receive(code, bits, s.mask[t], s.wires[t])
                    c = self.compatible(code, bits, symbols, word)
                    spent[p] = spent[p]+bits
                else:
                    c = np.ones((n, 24))
                w = W[p]*np.einsum('nhv,nv->nh', lik, c)
                W[p] = w = w/w.sum(1, keepdims=True)
                m = w@self.profiles
                got = truth[rows, (m >= m.max(1, keepdims=True)-1e-12).argmax(1)]
                loss[p].append(best-got)
                hit[p].append(got >= best-1e-12)
        if 'conjunta' in policies and T == 24:
            spent['conjunta'] = spent['conjunta']-25+23
        return dict(loss={p: np.array(v) for p, v in loss.items()}, hit={p: np.array(v) for p, v in hit.items()},
                    bits=spent, actions=np.array(actions))


def public_bit(one, a, n):
    return np.tile(one[a], (n, 1)), np.ones(n, int), np.full(n, 2)


def permuted(base):
    return np.unique(np.asarray(base, float)[ORDER], axis=0)


KNOWN = permuted([1, 1/3, -1/3, -1])


def unknown_multiset():
    """Three shapes, one with a repeated best mean, at three scales. Equal mass per shape and scale."""
    shapes = [[1, 1/3, -1/3, -1], [1, -1/3, -1/3, -1/3], [1, 1, -1, -1]]
    P, w = [], []
    for s in shapes:
        for scale in (.5, 1., 1.5):
            x = permuted(np.array(s)*scale)
            P.append(x)
            w.append(np.full(len(x), 1/9/len(x)))
    return np.concatenate(P), np.concatenate(w)
