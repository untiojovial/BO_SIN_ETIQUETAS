"""The loop, with a ledger that commits to the question before readings arrive."""
import hashlib, json, math, time
import numpy as np


class Ledger:
    def __init__(self, bit_budget=math.inf):
        self.bit_budget, self.rows = bit_budget, []
        self.message_bits = self.calendar_bits = self.readings = 0

    @property
    def bits_left(self):
        return self.bit_budget-self.message_bits

    def commit(self, t, batch, question, calendar_bits):
        if question.bits > self.bits_left:
            raise ValueError('question exceeds the remaining message budget')
        row = dict(t=t, batch=list(map(int, batch)), question=question.name, bits=question.bits,
                   previous=self.rows[-1]['commitment'] if self.rows else '')
        row['commitment'] = hashlib.sha256(json.dumps(row, sort_keys=True).encode()).hexdigest()
        self.message_bits += question.bits
        self.calendar_bits += calendar_bits
        self.readings += len(batch)
        self.rows.append(row)
        return row

    def verify(self):
        previous = ''
        for row in self.rows:
            body = {k: row[k] for k in ('t', 'batch', 'question', 'bits', 'previous')}
            if row['previous'] != previous or row['commitment'] != hashlib.sha256(
                    json.dumps(body, sort_keys=True).encode()).hexdigest():
                return False
            previous = row['commitment']
        return True


def run(lab, posterior, policy, rounds, rng, bit_budget=math.inf, flip=0.):
    """The policy touches 'lab' only through measure(). Returns the ledger."""
    book = Ledger(bit_budget)
    for t in range(rounds):
        start = time.perf_counter()
        batch, question, info = policy.choose(posterior, rng, book.bits_left, t)
        row = book.commit(t, batch, question, policy.calendar_bits)
        seen = lab.measure(batch, question)
        usable = question if seen.slots_kept else None            # sorted storage voids slots
        posterior.update(batch, seen.values, usable, seen.message, flip, rng)
        mean = posterior.mean()
        row.update(info, values=seen.values.tolist(), message=seen.message,
                   recommended=int(np.flatnonzero(mean >= mean.max()-1e-12)[0]),
                   components=posterior.size, seconds=time.perf_counter()-start)
    return book
