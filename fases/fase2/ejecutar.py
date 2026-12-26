"""Run every audit of phase 2, up to four single-threaded processes at a time."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAMES = [p.stem for p in sorted(HERE.glob('[a-i]_*.py'))]


def one(name):
    r = subprocess.run([sys.executable, '-B', f'{name}.py'], cwd=HERE, capture_output=True, text=True,
                       env=dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1'))
    print((r.stdout+r.stderr).strip(), flush=True)
    return r.returncode


if __name__ == '__main__':
    for p in HERE.glob('*.py'):
        assert 'from src' not in p.read_text(encoding='utf-8').replace("'from src'", '')
    with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        raise SystemExit(max(pool.map(one, NAMES)))
