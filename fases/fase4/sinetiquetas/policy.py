"""Policies. A choice (batch, question) depends on the posterior and public randomness."""
from dataclasses import dataclass
import math
import numpy as np
from .questions import library, anonymous


@dataclass(frozen=True)
class Costs:
    reading: float = 1.
    bit: float = 0.
    calendar_bit: float = 0.      # telling the recorder which question was chosen

    def price(self, question, calendar_bits=0.):
        return self.reading*question.m+self.bit*question.bits+self.calendar_bit*calendar_bits


class Planner:
    """One-step value of information over batch, question and message length.

    rule 'gain'  largest expected improvement of the final recommendation
    rule 'rate'  largest improvement per unit of cost
    The expectation over readings is simulated because the posterior is a mixture; no
    closed-form Gaussian acquisition is applied to it.
    """

    def __init__(self, menu, fantasies=64, rule='gain', costs=Costs(), questions=None,
                 max_bits=None, flip=0.):
        self.menu = [tuple(e) for e in menu]
        self.fantasies, self.rule, self.costs, self.flip = fantasies, rule, costs, flip
        sizes = {len(e) for e in self.menu}
        self.questions = questions or {m: library(m, max_bits) for m in sizes}
        self.options = sum(len(self.questions[len(e)]) for e in self.menu)
        self.calendar_bits = math.log2(self.options)

    def choose(self, posterior, rng, bits_left=math.inf, t=0):
        best = None
        for e in self.menu:
            qs = [q for q in self.questions[len(e)] if q.bits <= bits_left] or [anonymous(len(e))]
            y = posterior.fantasies(e, self.fantasies, rng)
            gain = posterior.value(e, qs, y, self.flip)
            for g, q in zip(gain, qs):
                s = g/self.costs.price(q, self.calendar_bits) if self.rule == 'rate' else g
                # Ties at 1e-12 go to fewer bits, then to the earlier batch.
                if best is None or s > best[0]+1e-12 or (abs(s-best[0]) <= 1e-12 and q.bits < best[2].bits):
                    best = (s, e, q, g)
        return best[1], best[2], dict(score=float(best[0]), gain=float(best[3]))


class Scripted:
    """Public calendar: no calendar bits once both ends share the schedule."""
    calendar_bits = 0.

    def __init__(self, schedule):
        self.schedule = schedule

    def choose(self, posterior, rng, bits_left=math.inf, t=0):
        batch, q = self.schedule(t)
        return tuple(batch), (q if q.bits <= bits_left else anonymous(len(batch))), {}
