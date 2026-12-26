"""Measurement side. Owns the truth and the placement; the policy only gets Observation."""
from dataclasses import dataclass
import multiprocessing as mp
import numpy as np


@dataclass(frozen=True)
class Observation:
    values: np.ndarray            # one reading per slot
    message: object               # int, or None when it was lost or never sent
    slots_kept: bool = True       # False if storage sorted the readings


class Recorder:
    """Reads the placement and nothing else. There is no argument through which a reading,
    a score or the truth could enter."""

    def emit(self, question, placement):
        return question.answer(placement)


class Simulator:
    def __init__(self, truth, noise, seed, flip=0., erase=0., sort_values=False):
        self.__truth = np.asarray(truth, float).copy()
        self.__rng = np.random.default_rng(seed)
        self.__recorder = Recorder()
        self.noise, self.flip, self.erase, self.sort_values = noise, flip, erase, sort_values

    def measure(self, batch, question):
        batch = np.asarray(batch, int)
        if question.m != len(batch) or len(set(batch.tolist())) != len(batch):
            raise ValueError('a batch holds distinct candidates and matches its question')
        r = self.__rng
        placement = r.permutation(len(batch))
        message = self.__recorder.emit(question, placement)      # before any value exists
        values = self.__truth[batch[placement]]+self.noise*r.normal(size=len(batch))
        flip, erase, shift = r.random(), r.random(), r.random()
        if flip < self.flip and question.symbols > 1:
            message = (message+1+int(shift*(question.symbols-1))) % question.symbols
        if erase < self.erase or question.symbols == 1:
            message = None
        if self.sort_values:
            values = np.sort(values)
        return Observation(values, message, not self.sort_values)


def _serve(pipe, args, kwargs):
    lab = Simulator(*args, **kwargs)
    while True:
        request = pipe.recv()
        if request is None:
            return
        try:
            pipe.send((True, lab.measure(*request)))
        except Exception as e:                                   # reported, not swallowed
            pipe.send((False, f'{type(e).__name__}: {e}'))


class IsolatedLab:
    """Same interface, with truth and placements held by another process."""

    def __init__(self, truth, noise, seed, **kwargs):
        ctx = mp.get_context('spawn')
        self._pipe, child = ctx.Pipe()
        self._process = ctx.Process(target=_serve, args=(child, (truth, noise, seed), kwargs), daemon=True)
        self._process.start()
        self._process._args = ()                                 # drop the parent's reference
        child.close()

    def measure(self, batch, question):
        self._pipe.send((batch, question))
        ok, out = self._pipe.recv()
        if not ok:
            raise RuntimeError(out)
        return out

    def close(self):
        if self._process.is_alive():
            self._pipe.send(None)
            self._process.join(10)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
