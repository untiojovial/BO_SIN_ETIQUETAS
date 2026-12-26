"""Applied exercise with simulated planner results of AxisForge, phase V (read only).

A second process keeps the named table. In each round it draws a product family and an object of
that family, runs the four planners (looks up how many candidates each one examined before its
first feasible grasp), permutes the four readings and hands over readings and message. The policy
process never opens the table of the evaluation families.

    python -B axisforge_tabla.py PATH_TO_AXISFORGE3D
"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import gzip, hashlib, json, math, multiprocessing as mp, sys, time
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'fase4'))
import sinetiquetas as se
import motor as mo
from sinetiquetas.lab import Observation, Recorder

TABLE = 'research/phase5/results/test_rows.json.gz'
METHODS = ['default', 'heuristic:antipodal', 'box', 'learned']
SPLIT_SEED, TRIAL_SEED = 950000, 951000
DEVELOPMENT, BLOCKS, PER_BLOCK, TRIALS, ROUNDS, CAP, FANTASIES = 20, 10, 6, 32, 24, 48, 64
POLICIES = ['ninguna', 'rotacion', 'KG', 'rafaga', 'pack16', 'ocasional', 'completas']


def families(root):
    """family -> objects x planners, score = -ln(candidates examined). Feasible objects only."""
    rows = json.load(gzip.open(Path(root)/TABLE))['rows']
    value = {}
    for r in rows:
        if r['experiment'] == 'B' and r['gripper'] == 80 and r['found1'] and r['method'] in METHODS:
            value.setdefault(r['part'], {})[r['method']] = -math.log(r['examined1'])
    out = {}
    for part in sorted(value):
        out.setdefault(part.split('_')[0], []).append([value[part][m] for m in METHODS])
    return {k: np.array(v) for k, v in out.items()}


def split(root):
    f = families(root)
    names = np.random.default_rng(SPLIT_SEED).permutation(sorted(f))
    return f, list(names[:DEVELOPMENT]), names[DEVELOPMENT:DEVELOPMENT+BLOCKS*PER_BLOCK].reshape(BLOCKS, PER_BLOCK)


def scale(root):
    """Noise and prior scales, from the development families only. Families weigh the same."""
    f, dev, _ = split(root)
    x = [v-v.mean(1, keepdims=True) for v in (f[k] for k in dev)]
    mean = np.mean([v.mean(0) for v in x], 0)
    var = np.mean([((v-mean)**2).mean() for v in x])*4/3
    return math.sqrt(var), float(np.sqrt((mean**2).sum()/3)), mean.tolist()


def serve(pipe, root, block):
    """The internal table lives here."""
    f, _, blocks = split(root)
    mine = [f[k]-f[k].mean(1, keepdims=True) for k in blocks[block]]
    truth = np.mean([v.mean(0) for v in mine], 0)
    recorder, rng = Recorder(), None
    while (request := pipe.recv()) is not None:
        kind, arg = request
        if kind == 'trial':
            rng = np.random.default_rng([TRIAL_SEED, block, arg])
            pipe.send(None)
        elif kind == 'measure':
            v = mine[rng.integers(PER_BLOCK)]
            scores, place = v[rng.integers(len(v))], rng.permutation(4)
            message = recorder.emit(arg, place)
            pipe.send(Observation(scores[place], message if arg.symbols > 1 else None))
        elif kind == 'evaluate':
            pipe.send([(float(truth.max()-truth[i]), bool(truth[i] == truth.max())) for i in arg])


def question(name, t, phase, pair):
    if name == 'completas' or (name in ('rafaga', 'pack16') and t in (0, 5, 10, 15)) or \
            (name == 'ocasional' and math.floor(.2*(t+1)+phase) > math.floor(.2*t+phase)):
        return [se.full(4)]
    if name == 'KG':
        return mo.ONE_BIT
    if name == 'rotacion':
        return [se.half_position(4, t % 4)]
    if name == 'rafaga' and t >= 20:
        return [se.half_position(4, t-20)]
    if name == 'pack16' and t == 23:
        return [mo.PACK16[pair]]
    return [se.anonymous(4)]


def run_block(arg):
    root, block, noise, prior = arg
    ctx = mp.get_context('spawn')
    pipe, child = ctx.Pipe()
    process = ctx.Process(target=serve, args=(child, root, block))
    process.start()
    out = {p: dict(loss=[], hit=[], bits=0) for p in POLICIES}
    try:
        for trial in range(TRIALS):
            public = np.random.default_rng([TRIAL_SEED+1, block, trial])
            phase, pair = public.random(), int(public.integers(6))
            for p in POLICIES:
                pipe.send(('trial', trial))
                pipe.recv()
                rng, picks = np.random.default_rng([TRIAL_SEED+2, block, trial]), []
                post = se.GaussianMixture(prior**2*(np.eye(4)-.25)*4/3, noise, cap=CAP)
                for t in range(ROUNDS):
                    qs = question(p, t, phase, pair)
                    q = qs[0] if len(qs) == 1 else \
                        se.Planner([(0, 1, 2, 3)], FANTASIES, questions={4: qs}).choose(post, rng)[1]
                    pipe.send(('measure', q))
                    seen = pipe.recv()
                    post.update(range(4), seen.values, q, seen.message, 0., rng)
                    out[p]['bits'] += q.bits/TRIALS
                    picks.append(post.incumbent())
                pipe.send(('evaluate', picks))
                r = pipe.recv()
                out[p]['loss'].append([x for x, _ in r])
                out[p]['hit'].append(r[-1][1])
    finally:
        pipe.send(None)
        process.join(10)
    return {p: dict(path=np.mean(v['loss'], 0).round(6).tolist(), loss=float(np.mean([x[-1] for x in v['loss']])),
                    hit=float(np.mean(v['hit'])), bits=v['bits']) for p, v in out.items()}


def main(root):
    start = time.time()
    noise, prior, dev = scale(root)
    with ProcessPoolExecutor(2) as pool:                        # two policies + two table processes
        blocks = list(pool.map(run_block, [(root, b, noise, prior) for b in range(BLOCKS)]))
    f, dev_names, groups = split(root)
    costs = json.loads((Path(root)/'research/phase5/results/costs.json').read_text())['catalogues']['80']
    each = costs['exhaustive_solve_s']['mean']/costs['candidates']['mean']
    used = np.concatenate([f[k] for g in groups for k in g])
    out = dict(kind='simulated planner results, no physical trials', table=TABLE,
               sha256=hashlib.sha256((Path(root)/TABLE).read_bytes()).hexdigest(), methods=METHODS,
               development_families=len(dev_names), evaluation_families=[list(map(str, g)) for g in groups],
               objects_evaluation=int(sum(len(f[k]) for g in groups for k in g)),
               noise=noise, prior_sd=prior, development_mean=dev, rounds=ROUNDS, trials=TRIALS, particles=CAP,
               truth=[np.mean([(f[k]-f[k].mean(1, keepdims=True)).mean(0) for k in g], 0).round(6).tolist() for g in groups],
               final_loss={p: [b[p]['loss'] for b in blocks] for p in POLICIES},
               hit={p: [b[p]['hit'] for b in blocks] for p in POLICIES},
               mean_path={p: np.mean([b[p]['path'] for b in blocks], 0).round(6).tolist() for p in POLICIES},
               message_bits={p: float(np.mean([b[p]['bits'] for b in blocks])) for p in POLICIES},
               costs=dict(bits_full_identity_per_round=5,
                          seconds_recompute_batch=float(4*costs['generate_s']['mean']+each*np.exp(-used).sum(1).mean()),
                          seconds_per_candidate=each))
    (HERE/'resultados/axisforge_tabla.json').write_text(json.dumps(out)+'\n')
    print(f'{time.time()-start:.0f} s')


if __name__ == '__main__':
    main(sys.argv[1])
