"""Transfer beyond the finite prior: GP prior with a batch menu, and frozen test functions.

Uses the phase 4 component (Gaussian mixture, particles). Policies are paired: the simulator
draws the same placements and slot noises for all of them.
"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json, math, sys, time
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'fase4'))
import sinetiquetas as se
import motor as mo

GRID = np.array([(a, b) for a in np.linspace(0, 1, 3) for b in np.linspace(0, 1, 4)])
MENU = [(0, 1, 2, 3), (4, 5, 6, 7), (8, 9, 10, 11), (0, 5, 10, 3), (4, 9, 2, 7), (8, 1, 6, 11)]
LENGTH, NOISE, ROUNDS, CAP, FANTASIES, PER_BLOCK, BLOCKS = .5, 1., 12, 32, 32, 8, 40
GP_SEED, FUNCTION_SEED = 930000, 940000
POLICIES = ['ninguna', 'azar+rotacion', 'lote+rotacion', 'KG_conjunto', 'ocasional', 'completas']


def functions():
    """Eight standard two-dimensional problems, maximized, on the grid scaled to their domain."""
    def box(lo, hi):
        return np.asarray(lo)+GRID*(np.asarray(hi)-np.asarray(lo))
    out = {}
    x, y = box([-5, 0], [10, 15]).T
    out['branin'] = -((y-5.1*x**2/(4*np.pi**2)+5*x/np.pi-6)**2+10*(1-1/(8*np.pi))*np.cos(x)+10)
    x, y = box([-2, -1], [2, 1]).T
    out['camel6'] = -((4-2.1*x**2+x**4/3)*x**2+x*y+(-4+4*y**2)*y**2)
    x, y = box([-2, -1], [2, 3]).T
    out['rosenbrock'] = -(100*(y-x**2)**2+(1-x)**2)
    x, y = box([-5, -5], [5, 5]).T
    out['himmelblau'] = -((x**2+y-11)**2+(x+y**2-7)**2)
    out['styblinski'] = -.5*(x**4-16*x**2+5*x+y**4-16*y**2+5*y)
    x, y = box([-1, -2], [4, 3]).T
    out['ackley'] = -(-20*np.exp(-.2*np.sqrt((x*x+y*y)/2))-np.exp((np.cos(2*np.pi*x)+np.cos(2*np.pi*y))/2)+20+np.e)
    x, y = box([-10, -10], [10, 10]).T
    out['booth'] = -((x+2*y-7)**2+(2*x+y-5)**2)
    x, y = box([-1.5, -3], [4, 4]).T
    out['mccormick'] = -(np.sin(x+y)+(x-y)**2-1.5*x+2.5*y+1)
    return {k: (v-v.mean())/v.std() for k, v in out.items()}


def history(truth, seed):
    K = se.matern52(GRID, LENGTH)
    phase = np.random.default_rng([seed, 1]).random()
    res = {}
    for name in POLICIES:
        lab = se.Simulator(truth, NOISE, [seed, 2])
        rng, menu_rng = np.random.default_rng([seed, 3]), np.random.default_rng([seed, 4])
        post, losses, decide, bits = se.GaussianMixture(K, NOISE, cap=CAP), [], 0., 0
        for t in range(ROUNDS):
            whole = name == 'completas' or (name == 'ocasional' and
                                            math.floor(.2*(t+1)+phase) > math.floor(.2*t+phase))
            q = [se.full(4)] if whole else {'ninguna': [se.anonymous(4)], 'ocasional': [se.anonymous(4)],
                                            'KG_conjunto': mo.ONE_BIT}.get(name, [se.half_position(4, t % 4)])
            menu = [MENU[menu_rng.integers(len(MENU))]] if name.startswith('azar') else MENU
            start = time.perf_counter()
            batch, question, _ = se.Planner(menu, FANTASIES, questions={4: q}).choose(post, rng)
            decide += time.perf_counter()-start
            seen = lab.measure(batch, question)
            post.update(batch, seen.values, question, seen.message, 0., rng)
            bits += question.bits
            losses.append(truth.max()-truth[post.incumbent()])
        res[name] = dict(loss=losses, hit=bool(losses[-1] <= 1e-12), seconds=decide/ROUNDS, bits=bits)
    return res


def job(arg):
    kind, key, seed = arg
    if kind == 'gp':
        L = np.linalg.cholesky(se.matern52(GRID, LENGTH)+1e-10*np.eye(len(GRID)))
        truth = L@np.random.default_rng([seed, 0]).normal(size=len(GRID))
    else:
        truth = functions()[key]
    return kind, key, history(truth, seed)


def main():
    jobs = [('gp', b, GP_SEED+b*PER_BLOCK+h) for b in range(BLOCKS) for h in range(PER_BLOCK)]
    names = list(functions())
    jobs += [('funcion', k, FUNCTION_SEED+40*i+h) for i, k in enumerate(names) for h in range(40)]
    start, res = time.time(), {}
    with ProcessPoolExecutor(4) as pool:
        for kind, key, r in pool.map(job, jobs, chunksize=4):
            res.setdefault((kind, key), []).append(r)
    out = dict(config=dict(length=LENGTH, noise=NOISE, rounds=ROUNDS, particles=CAP, fantasies=FANTASIES, menu=MENU,
                           candidates=len(GRID), seeds=[GP_SEED, FUNCTION_SEED]), gp={}, functions={})
    blocks = [res['gp', b] for b in range(BLOCKS)]
    for p in POLICIES:
        out['gp'][p] = dict(final_loss=[float(np.mean([r[p]['loss'][-1] for r in rs])) for rs in blocks],
                            hits=[sum(r[p]['hit'] for r in rs) for rs in blocks],
                            mean_path=np.mean([r[p]['loss'] for rs in blocks for r in rs], 0).round(6).tolist(),
                            message_bits=float(np.mean([r[p]['bits'] for rs in blocks for r in rs])),
                            seconds_per_question=float(np.mean([r[p]['seconds'] for rs in blocks for r in rs])))
    for k in names:
        out['functions'][k] = {p: dict(losses=[r[p]['loss'][-1] for r in res['funcion', k]],
                                       hits=sum(r[p]['hit'] for r in res['funcion', k])) for p in POLICIES}
    (HERE/'resultados/transferencia.json').write_text(json.dumps(out)+'\n')
    print(f'{time.time()-start:.0f} s')


if __name__ == '__main__':
    main()
