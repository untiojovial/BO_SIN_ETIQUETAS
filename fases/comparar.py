"""Compara los resultados regenerados con los guardados, hoja a hoja.

    python -B fases/comparar.py REFERENCIA COPIA

Se ignoran solo los campos que miden el reloj o la memoria. Las demás hojas deben coincidir con error
relativo de 1e-9. Se informa de la primera diferencia y no se ajusta nada.
"""
from pathlib import Path
import json, math, re, sys

CLOCK = re.compile(r'(^|_)seconds|megabytes|^utc$')


def leaves(x, path=''):
    if isinstance(x, dict):
        for k, v in x.items():
            if not CLOCK.search(k):
                yield from leaves(v, f'{path}/{k}')
    elif isinstance(x, list):
        yield f'{path}#', len(x)
        for i, v in enumerate(x):
            yield from leaves(v, f'{path}/{i}')
    else:
        yield path, x


def same(a, b):
    if type(a) in (int, float) and type(b) in (int, float):
        return a == b or math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)
    return a == b


def main(ref, new):
    failures = 0
    files = [p for d in ('fase2/resultados', 'fase4/resultados', 'fase5/resultados', 'fase6/resultados', 'articulo/figuras')
             for p in sorted((ref/'fases'/d).glob('*.json'))]
    for p in files:
        name = p.relative_to(ref)
        A = dict(leaves(json.loads(p.read_text())))
        B = dict(leaves(json.loads((new/name).read_text()))) if (new/name).exists() else {}
        bad = [k for k in A.keys() | B.keys() if k not in A or k not in B or not same(A[k], B[k])]
        exact = sum(k in B and A[k] == B[k] for k in A)
        print(f"{'OK ' if not bad else 'MAL'} {name}: {len(A)} hojas, {exact} idénticas bit a bit"
              + (f'. Primera diferencia: {min(bad)}' if bad else ''))
        failures += bool(bad)
    a, b = ((r/'fases/articulo/manuscript.md').read_text().splitlines() for r in (ref, new))
    # El único párrafo del artículo con tiempos medidos empieza por **Approximation.**
    odd = [i for i, (x, y) in enumerate(zip(a, b), 1) if x != y and not x.startswith('**Approximation.**')]
    print(f"{'MAL' if odd or len(a) != len(b) else 'OK '} fases/articulo/manuscript.md: mismo texto y cifras"
          + (f', salvo las líneas {odd[:5]}' if odd else ', salvo los milisegundos medidos'))
    failures += bool(odd) or len(a) != len(b)
    return failures


if __name__ == '__main__':
    sys.exit(bool(main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())))
