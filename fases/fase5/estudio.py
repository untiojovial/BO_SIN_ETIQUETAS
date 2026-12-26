"""Confirmatory study and robustness grid. The plan is in PREREGISTRO.md.

    python -B estudio.py            all studies (4 processes)
    python -B estudio.py literal    one of them
"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json, sys, time
import numpy as np
import motor as mo

HERE = Path(__file__).resolve().parent
N, T, F = 128, 24, 64
STUDIES = {
    'literal': dict(seeds=(900000, 40)),
    'ampliacion': dict(seeds=(910000, 400)),
    'delta_0.25': dict(seeds=(920000, 40), delta=.25),
    'delta_1': dict(seeds=(921000, 40), delta=1.),
    'delta_2': dict(seeds=(922000, 40), delta=2.),
    'error_5_conocido': dict(seeds=(923000, 40), flip=.05),
    'error_5_ignorado': dict(seeds=(923000, 40), flip=.05, aware=False),
    'error_15_conocido': dict(seeds=(923000, 40), flip=.15),
    'error_15_ignorado': dict(seeds=(923000, 40), flip=.15, aware=False),
    'multiconjunto_desconocido': dict(seeds=(924000, 40), unknown=True),
}


def block(job):
    name, seed = job
    c = STUDIES[name]
    P, w = mo.unknown_multiset() if c.get('unknown') else (mo.KNOWN, None)
    e = mo.Engine(P, w, c.get('delta', .5), c.get('flip', 0.), c.get('aware', True))
    start = time.process_time()
    out = e.run(mo.Streams(seed, N, T, F, e.w0))
    return name, seed, dict(
        loss={p: v.mean(1).round(12).tolist() for p, v in out['loss'].items()},
        hits={p: int(v[-1].sum()) for p, v in out['hit'].items()},
        bits={p: float(v.mean()) for p, v in out['bits'].items()},
        cpu=time.process_time()-start)


def main(names):
    old = set()
    for f in (HERE.parents[1]/'results').glob('*.json'):
        stack = [json.loads(f.read_text())]
        while stack:
            x = stack.pop()
            if isinstance(x, (dict, list)):
                stack += list(x.values() if isinstance(x, dict) else x)
                old |= {int(k) for k in x if isinstance(x, dict) and str(k).isdigit()}
            elif isinstance(x, int):
                old.add(x)
    jobs = [(k, s) for k in names for s in range(STUDIES[k]['seeds'][0], sum(STUDIES[k]['seeds']))]
    assert not old & {s for _, s in jobs}, 'a new seed appears in the reference JSON'
    start, res = time.time(), {k: {} for k in names}
    with ProcessPoolExecutor(4) as pool:
        for name, seed, b in pool.map(block, jobs, chunksize=5):
            res[name][seed] = b
    folder = HERE/'resultados'
    folder.mkdir(exist_ok=True)
    for name, blocks in res.items():
        seeds = sorted(blocks)
        out = dict(study=name, config={k: v for k, v in STUDIES[name].items() if k != 'seeds'},
                   seeds=[seeds[0], seeds[-1]], blocks=len(seeds), histories_per_block=N, rounds=T, fantasies=F,
                   readings_per_history=4*T,
                   calendar_bits_per_question=mo.CALENDAR,
                   message_bits={p: float(np.mean([blocks[s]['bits'][p] for s in seeds])) for p in mo.POLICIES},
                   mean_path={p: np.mean([blocks[s]['loss'][p] for s in seeds], 0).round(6).tolist() for p in mo.POLICIES},
                   path_se={p: (np.std([blocks[s]['loss'][p] for s in seeds], 0, ddof=1)/len(seeds)**.5).round(6).tolist()
                            for p in mo.POLICIES},
                   final_loss={p: [blocks[s]['loss'][p][-1] for s in seeds] for p in mo.POLICIES},
                   hits={p: [blocks[s]['hits'][p] for s in seeds] for p in mo.POLICIES},
                   cpu_seconds_per_block=float(np.mean([blocks[s]['cpu'] for s in seeds])))
        (folder/f'{name}.json').write_text(json.dumps(out)+'\n')
        print(f'{name}: {len(seeds)} blocks', flush=True)
    print(f'{time.time()-start:.0f} s')


if __name__ == '__main__':
    main(sys.argv[1:] or list(STUDIES))
