"""Questions a recorder can answer about a placement, fixed before any reading exists.

A placement is a permutation p of 0..m-1: slot k holds member p[k] of the batch. A question
is a table with one symbol per placement, in lexicographic order of p.
"""
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, permutations
import math
import numpy as np


@lru_cache(None)
def orders(m):
    if not 1 <= m <= 5:
        raise ValueError('exact sums over placements are meant for batches of at most 5')
    a = np.array(list(permutations(range(m))))
    a.setflags(write=False)
    return a


@lru_cache(None)
def _index(m):
    return {tuple(p): i for i, p in enumerate(orders(m).tolist())}


@dataclass(frozen=True)
class Question:
    name: str
    m: int
    code: tuple

    def __post_init__(self):
        if len(self.code) != math.factorial(self.m) or set(self.code) != set(range(self.symbols)):
            raise ValueError('one symbol per placement, numbered from zero without gaps')

    @property
    def symbols(self):
        return max(self.code)+1

    @property
    def bits(self):
        """Fixed-length cost of one message."""
        return math.ceil(math.log2(self.symbols))

    def answer(self, placement):
        return self.code[_index(self.m)[tuple(int(i) for i in placement)]]

    @lru_cache(None)
    def cells(self):
        """Indicator matrix, symbols x placements."""
        return (np.array(self.code)[None] == np.arange(self.symbols)[:, None]).astype(float)


def _make(name, m, symbols):
    names = {}
    return Question(name, m, tuple(names.setdefault(s, len(names)) for s in symbols))


def anonymous(m):
    return Question('anonymous', m, (0,)*math.factorial(m))


def position(m, member, groups):
    """In which of 'groups' consecutive slot groups is this member?"""
    return _make(f'position{groups}({member})', m, [p.index(member)*groups//m for p in orders(m).tolist()])


def half_position(m, member):
    return position(m, member, 2)


def relative_order(m, i, j):
    return _make(f'order({i},{j})', m, [p.index(i) < p.index(j) for p in orders(m).tolist()])


def full(m):
    return Question('full', m, tuple(range(math.factorial(m))))


def piecewise(m, L, names=None):
    """A partition that attains the trace law with L messages, after renaming members."""
    if not 1 <= L <= math.factorial(m):
        raise ValueError('between 1 and m! messages')
    names = tuple(range(m)) if names is None else tuple(names)
    k = next(k for k in range(m, 0, -1) if k == 1 or L*math.factorial(k-1) <= math.factorial(m))
    groups = {}
    for i, p in enumerate(orders(m).tolist()):
        groups.setdefault(tuple(names[a] for a in p[:m-k]), []).append(i)
    extra, code = L-len(groups), [None]*math.factorial(m)
    for prefix, group in groups.items():
        parts = 1+min(k-1, extra)
        extra -= parts-1
        ref = min(set(range(m))-set(prefix))
        for i in group:
            slot = [names[a] for a in orders(m)[i]].index(ref)-(m-k)
            code[i] = (prefix, min(slot, parts-1))
    return _make(f'piecewise{L}{"".join(map(str, names))}', m, code)


def library(m, max_bits=None):
    """Menu used by the value-of-information policy, cheapest first."""
    q = [anonymous(m)]
    if m > 1:
        q += [half_position(m, i) for i in range(m)]
        q += [relative_order(m, i, j) for i, j in combinations(range(m), 2)]
        if m > 2:
            q += [position(m, i, m) for i in range(m)]
        q.append(full(m))
    unique = {tuple(x.code): x for x in reversed(q)}
    q = sorted(unique.values(), key=lambda x: (x.bits, x.name))
    return [x for x in q if max_bits is None or x.bits <= max_bits]


def joint_bits(questions):
    """Cost when the messages of several rounds are written as one mixed-radix number."""
    return math.ceil(math.log2(math.prod(q.symbols for q in questions)))
