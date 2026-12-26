"""Particles against the exact posterior on short histories, calibration, time and memory.

GP prior on twelve points, batches of four, noise one (the transfer setting of phase 5).
Three rounds with one bit give 12^3 = 1728 exact components, with no message 24^3 = 13824.
"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json, sys, time, tracemalloc
import numpy as np
from scipy.stats import chi2

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/'fase5')]
import sinetiquetas as se
import motor as mo
import transferencia as tr

SEED, HISTORIES, CAPS, DRAWS = 970000, (200, 400), (32, 128, 512), 19      # without and with a bit
K = se.matern52(tr.GRID, tr.LENGTH)
ROOT = np.linalg.cholesky(K+1e-10*np.eye(len(K)))


def draw(post, rng, count):
    c = rng.choice(post.size, size=count, p=np.exp(post.logw))
    L = np.linalg.cholesky(post.cov+1e-10*np.eye(len(K)))
    return post.mu[c]+rng.normal(size=(count, len(K)))@L.T


def one(job):
    h, bit = job
    rng = np.random.default_rng([SEED, h, bit])
    truth = ROOT@rng.normal(size=len(K))
    lab = se.Simulator(truth, tr.NOISE, [SEED, h, bit, 1])
    posts = {None: se.GaussianMixture(K, tr.NOISE)}
    posts.update({c: se.GaussianMixture(K, tr.NOISE, cap=c) for c in CAPS})
    for t in range(3):
        batch = tr.MENU[rng.integers(len(tr.MENU))]
        q = mo.ONE_BIT[rng.integers(10)] if bit else se.anonymous(4)
        seen = lab.measure(batch, q)
        for c, p in posts.items():
            p.update(batch, seen.values, q, seen.message, 0., np.random.default_rng([SEED, h, bit, 2, t]))
    exact, out = posts[None], {}
    y = exact.fantasies(tr.MENU[0], 16 if bit else 3, rng)
    v = exact.value(tr.MENU[0], mo.ONE_BIT, y)
    for c, p in posts.items():
        s = draw(p, np.random.default_rng([SEED, h, bit, 3]), DRAWS)
        i = p.incumbent()
        w = p.value(tr.MENU[0], mo.ONE_BIT, y, incumbent=exact.incumbent())
        best = p.mean().max()
        out[str(c)] = dict(components=p.size, mean_error=float(abs(p.mean()-exact.mean()).max()),
                           same_choice=bool(i == exact.incumbent()), value_lost=float(exact.mean().max()-exact.mean()[i]),
                           kg_error=float(abs(w-v).max()), rank=int((s[:, i] < truth[i]).sum()),
                           predicted_loss=float((s.max(1)-s[:, i]).mean()), loss=float(truth.max()-truth[i]))
    return bit, out


def cost():
    """Seconds and peak memory of one full decision, six batches times ten questions."""
    rows = {}
    for c in CAPS:
        rng = np.random.default_rng(1)
        post = se.GaussianMixture(K, tr.NOISE, cap=c)
        lab = se.Simulator(ROOT@rng.normal(size=len(K)), tr.NOISE, 5)
        for t in range(5):
            seen = lab.measure(tr.MENU[t], se.anonymous(4))
            post.update(tr.MENU[t], seen.values, None, None, 0., rng)
        plan = se.Planner(tr.MENU, tr.FANTASIES, questions={4: mo.ONE_BIT})
        start = time.perf_counter()
        for _ in range(5):
            plan.choose(post, rng)
        seconds = (time.perf_counter()-start)/5
        tracemalloc.start()
        plan.choose(post, rng)
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        rows[c] = dict(seconds_per_decision=seconds, seconds_per_question=seconds/60, peak_megabytes=peak/1e6,
                       state_kilobytes=(post.mu.nbytes+post.logw.nbytes+post.cov.nbytes)/1e3)
    return rows


def main():
    start, rows = time.time(), {0: [], 1: []}
    with ProcessPoolExecutor(4) as pool:
        for bit, r in pool.map(one, [(h, b) for b in (0, 1) for h in range(HISTORIES[b])], chunksize=10):
            rows[bit].append(r)
    out = dict(histories=HISTORIES, rounds=3, seed=SEED, cost=cost())
    for bit, name in ((0, 'sin_mensaje'), (1, 'un_bit')):
        out[name], N = {}, HISTORIES[bit]
        for c in ('None', *map(str, CAPS)):
            get = lambda k: np.array([r[c][k] for r in rows[bit]], float)
            n = np.bincount(get('rank').astype(int), minlength=DRAWS+1).reshape(-1, 2).sum(1)
            x = ((n-N/10)**2/(N/10)).sum()
            gap = get('loss')-get('predicted_loss')
            out[name]['exacto' if c == 'None' else c] = dict(
                components=float(get('components').mean()), mean_error=float(get('mean_error').mean()),
                mean_error_p95=float(np.quantile(get('mean_error'), .95)), same_choice=float(get('same_choice').mean()),
                value_lost=float(get('value_lost').mean()), kg_error=float(get('kg_error').mean()),
                rank_counts=n.tolist(), rank_p_value=float(chi2.sf(x, 9)),
                loss=float(get('loss').mean()), loss_minus_predicted=float(gap.mean()),
                loss_minus_predicted_se=float(gap.std(ddof=1)/N**.5))
    (HERE/'resultados').mkdir(exist_ok=True)
    (HERE/'resultados/calibracion.json').write_text(json.dumps(out, indent=1)+'\n')
    for name in ('sin_mensaje', 'un_bit'):
        for c, r in out[name].items():
            print(name, c, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
    print(json.dumps(out['cost']), f'{time.time()-start:.0f} s')


if __name__ == '__main__':
    main()
