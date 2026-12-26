"""Helpers for the audit. Nothing here, or in any file of this folder, imports src/."""
import json, math, sys, time
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent


def partitions(n, largest=None):
    """Integer partitions, used both for conjugacy classes and for irreducibles."""
    if n == 0:
        yield ()
        return
    for k in range(min(n, largest or n), 0, -1):
        for rest in partitions(n-k, k):
            yield (k,)+rest


@lru_cache(None)
def character(shape, cycle):
    """Murnaghan-Nakayama rule on beta numbers. Exact integers."""
    if not cycle:
        return 1
    n = len(shape)
    beta = [shape[i]+n-1-i for i in range(n)]
    total = 0
    for b in beta:
        c = b-cycle[0]
        if c < 0 or c in beta:
            continue
        sign = (-1)**sum(c < x < b for x in beta)
        new = sorted([x for x in beta if x != b]+[c], reverse=True)
        total += sign*character(tuple(new[j]-(n-1-j) for j in range(n)), cycle[1:])
    return total


def class_size(cycle):
    z = 1
    for k in set(cycle):
        z *= k**cycle.count(k)*math.factorial(cycle.count(k))
    return math.factorial(sum(cycle))//z


def save(name, data, started):
    data = dict(data, seconds=round(time.perf_counter()-started, 2))
    (HERE/'resultados').mkdir(exist_ok=True)
    (HERE/'resultados'/f'{name}.json').write_text(
        json.dumps(data, indent=1, ensure_ascii=False, allow_nan=False)+'\n', encoding='utf-8')
    print(name, 'OK', data['seconds'], 's')
    if '-v' in sys.argv:
        print(json.dumps(data, indent=1, ensure_ascii=False))
