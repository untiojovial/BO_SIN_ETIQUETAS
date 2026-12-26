"""Ads with fewer labels than ads. Rates are Gamma; a label total is Poisson; the decoder is Bayesian.

Conversions arrive with the label chosen before the ad was shown and nothing else, as in the two-digit
postbacks of Apple's SKAdNetwork and AdAttributionKit. All policies spend the same expected conversions.
"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json, sys, time
import numpy as np
from scipy.sparse import csr_matrix

HERE = Path(__file__).resolve().parent
FORCED = ('fijos', 'grupos_rotan', 'grupos_adaptan')               # every ad is on the air in every round
FREE = ('solo_k', 'sueltos_rotan', 'sueltos_adaptan')              # K ads on the air, one label each
POLICIES = FORCED+FREE+('cuatro_cifras',)
BASE = dict(K=11, rounds=22, volume=550., cv=.3, lag=0., aware=True, demand=0., histories=32, sweeps=(80, 220), linear=False, policies=POLICIES)
LAG = dict(lag=.25, policies=('grupos_rotan', 'sueltos_rotan'))
STUDIES = {
    'referencia': dict(seeds=(980000, 100)),
    'cv_0.15': dict(seeds=(981000, 16), cv=.15),
    'cv_0.6': dict(seeds=(982000, 16), cv=.6),
    'cv_1': dict(seeds=(983000, 16), cv=1.),
    'cv_2': dict(seeds=(984000, 16), cv=2.),
    'volumen_bajo': dict(seeds=(985000, 16), volume=137.5),
    'retraso_conocido': dict(seeds=(986000, 16), **LAG),
    'retraso_ignorado': dict(seeds=(986000, 16), aware=False, **LAG),
    'demanda_variable': dict(seeds=(988000, 24), demand=.3, policies=('grupos_rotan', 'sueltos_rotan', 'cuatro_cifras')),
    'escala_real': dict(seeds=(987000, 40), K=97, rounds=12, volume=9700., histories=8, linear=True,
                        policies=tuple(p for p in POLICIES if p != 'grupos_adaptan'))}


def decode(direct, exposure, shared, shape, rng, burn, keep):
    """Posterior mean of every rate. 'direct' holds counts of ads with their own label.
    'shared' lists (members, weights, totals); totals are split among members by Gibbs sampling."""
    B, m = direct.shape
    if not shared:
        return (shape+direct)/(shape+exposure)
    base = np.arange(B)[:, None, None]*m
    rate, acc = np.ones((B, m)), np.zeros((B, m))
    for k in range(burn+keep):
        count = direct.copy()
        for members, weights, totals in shared:
            p = weights*rate.ravel()[base+members]
            z = rng.multinomial(totals, p/p.sum(-1, keepdims=True))
            count += np.bincount((base+members).ravel(), z.ravel(), B*m).reshape(B, m)
        rate = rng.standard_gamma(shape+count)/(shape+exposure)
        if k >= burn:
            acc += (shape+count)/(shape+exposure)
    return acc/keep


def decode_demand(shared, m, shape, dshape, rng, burn, keep):
    """As decode, when every round also has an unknown demand factor with a Gamma prior of mean one."""
    B = len(shared[0][2])
    base, ad = np.arange(B)[:, None, None]*m, np.arange(B)[:, None, None]
    rate, acc = np.ones((B, m)), np.zeros((B, m))
    for k in range(burn+keep):
        count, exposure = np.zeros((B, m)), np.zeros((B, m))
        for members, weights, totals in shared:
            p = weights*rate.ravel()[base+members]
            e = rng.standard_gamma(dshape+totals.sum(1))/(dshape+p.sum((1, 2)))
            z = rng.multinomial(totals, p/p.sum(-1, keepdims=True))
            count += np.bincount((base+members).ravel(), z.ravel(), B*m).reshape(B, m)
            np.add.at(exposure, (ad, members), weights*e[:, None, None])
        rate = rng.standard_gamma(shape+count)/(shape+exposure)
        if k >= burn:
            acc += (shape+count)/(shape+exposure)
    return acc/keep


def linear_mean(shared, m, shape):
    """Best linear estimate, for groups at full scale where Gibbs would be slow."""
    B, out = len(shared[0][2]), []
    for b in range(B):
        mem, w, y = (np.concatenate([x[i][b] for x in shared]) for i in range(3))
        H = csr_matrix((w.ravel(), mem.ravel(), np.arange(len(mem)+1)*mem.shape[1]), (len(mem), m))
        base, S = w.sum(1), (H@H.T).toarray()/shape
        S[np.diag_indices_from(S)] += base
        out.append(1+H.T@np.linalg.solve(S, y-base)/shape)
    return np.array(out)


def linear_draw(history, m, B, shape, volume, rng):
    """Posterior draw of the best linear model, used only to choose the next labels."""
    var = 1/shape
    prior = rng.normal(size=(B, m))*var**.5
    if not history:
        return prior
    H = np.concatenate([h for h, _ in history], 1)                # B, observations, m (expected counts at rate one)
    z = np.concatenate([y for _, y in history], 1)
    base = H.sum(-1)
    S = var*H@H.transpose(0, 2, 1)
    i = np.arange(S.shape[1])
    S[:, i, i] += base+1e-9
    r = z-base-np.einsum('boi,bi->bo', H, prior)-rng.normal(size=base.shape)*base**.5
    return prior+var*np.einsum('boi,bo->bi', H, np.linalg.solve(S, r[..., None])[..., 0])


def planes(K):
    x, y = np.divmod(np.arange(K*K), K)
    return np.array([(y-a*x) % K for a in range(K)]+[x])


def members_of(label, K):
    """label: (B, m) with equal groups. Returns (B, K, m/K) member lists."""
    return np.argsort(label, 1, kind='stable').reshape(len(label), K, -1)


def block(seed, c):
    K, T, V, B = c['K'], c['rounds'], c['volume'], c['histories']
    m, shape, (burn, keep) = K*K, 1/c['cv']**2, c['sweeps']
    # Independent streams: truth, public design, then outcomes and decoder of each policy.
    truth = np.random.default_rng([seed, 0]).standard_gamma(shape, (B, m))/shape
    lose, hit, best = {}, {}, truth.max(1)
    row = np.arange(B)[:, None]
    dshape = 1/c['demand']**2 if c['demand'] else None
    # Demand of the round: the same for every policy, because it does not depend on what is shown.
    level = np.random.default_rng([seed, 99]).standard_gamma(dshape, (T, B, 1))/dshape if dshape else np.ones((T, B, 1))
    assert not (c['lag'] and dshape)                                # not studied together
    for p in c['policies']:
        j = POLICIES.index(p)
        design, noise, inner = (np.random.default_rng([seed, 1+j, k]) for k in range(3))
        order = design.permuted(np.tile(np.arange(m), (B, 1)), axis=1)
        direct, exposure, shared, history, before = np.zeros((B, m)), np.zeros((B, m)), [], [], None
        if p == 'cuatro_cifras' and dshape:
            own = np.tile(np.arange(m)[:, None], (B, 1, 1))
            shared = [(own, np.full(own.shape, V/m), noise.poisson(V/m*truth*level[t])) for t in range(T)]
        elif p == 'cuatro_cifras':
            exposure += T*V/m
            direct += noise.poisson(exposure*truth)
        elif p in ('fijos', 'grupos_rotan'):
            table = planes(K)
            for t in range(T):
                label = np.empty((B, m), int)
                np.put_along_axis(label, order, np.tile(table[K if p == 'fijos' else t % (K+1)], (B, 1)), 1)
                mem = members_of(label, K)
                fresh, w = np.full(mem.shape, V/m), np.full(mem.shape, V/m)
                full = mem
                if c['lag']:
                    fresh = fresh*(1-c['lag'])
                    if before is not None:
                        full = np.concatenate([mem, before], 2)
                        fresh = np.concatenate([fresh, np.full(before.shape, V/m*c['lag'])], 2)
                totals = noise.poisson(level[t]*(fresh*truth[row[..., None], full]).sum(-1))
                shared.append((full, fresh, totals) if c['aware'] else (mem, w, totals))
                before = mem
        elif p == 'grupos_adaptan':
            for t in range(T):
                top = np.argsort(-linear_draw(history, m, B, shape, V, inner), 1, kind='stable')
                own, rest = top[:, :K-1], top[:, None, K-1:]
                y = noise.poisson(V/m*truth[row, own])
                total = noise.poisson(V/m*truth[row[..., None], rest].sum(-1))
                np.add.at(direct, (row, own), y)
                np.add.at(exposure, (row, own), V/m)
                shared.append((rest, np.full(rest.shape, V/m), total))
                H = np.zeros((B, K, m))
                H[row, np.arange(K-1), own] = V/m
                H[np.arange(B)[:, None], K-1, rest[:, 0]] = V/m
                history.append((H, np.c_[y, total]))
        else:                                                       # K ads on the air, one label each
            for t in range(T):
                if p == 'solo_k':
                    on = order[:, :K]
                elif p == 'sueltos_rotan':
                    if t and t % K == 0:
                        order = design.permuted(order, axis=1)
                    on = order[:, t % K*K:(t % K+1)*K]
                else:
                    draw = inner.standard_gamma(shape+direct)/(shape+exposure)
                    on = np.argsort(-draw, 1, kind='stable')[:, :K]
                if not c['lag'] and not dshape:
                    np.add.at(direct, (row, on), noise.poisson(V/K*truth[row, on]))
                    np.add.at(exposure, (row, on), V/K)
                    continue
                full, w = on[..., None], np.full((B, K, 1), V/K*(1-c['lag']))
                if c['lag'] and before is not None:
                    full, w = np.concatenate([full, before[..., None]], 2), np.concatenate([w, np.full((B, K, 1), V/K*c['lag'])], 2)
                totals = noise.poisson(level[t]*(w*truth[row[..., None], full]).sum(-1))
                shared.append((full, w, totals) if c['aware'] else (on[..., None], np.full((B, K, 1), V/K), totals))
                before = on
        for mem, w, _ in shared:
            np.add.at(exposure, (row[..., None], mem), w)
        arrived = T-(c['lag'] if c['aware'] else 0)                 # late conversions of the last round never arrive
        assert np.allclose(exposure.sum(1), arrived*V)
        if p == 'fijos':                                            # members of a group are exchangeable
            top = sum(y for _, _, y in shared).argmax(1)
            mean = np.zeros((B, m))
            mean[np.arange(B), members_of(label, K)[np.arange(B), top, 0]] = 1
        elif dshape:
            mean = decode_demand(shared, m, shape, dshape, inner, burn, keep)
        elif shared and c['linear']:
            mean = linear_mean(shared, m, shape)
        else:
            mean = decode(direct, exposure, shared, shape, inner, burn, keep)
        pick = mean.argmax(1)
        lose[p] = float((1-truth[np.arange(B), pick]/best).mean())
        hit[p] = float((truth[np.arange(B), pick] == best).mean())
    return dict(loss=lose, hit=hit)


def _one(args):
    return block(*args)


def run(name, pool=None):
    c = dict(BASE, **STUDIES[name])
    start, n = c.pop('seeds')
    todo = [(start+i, c) for i in range(n)]
    rows = list(pool.map(_one, todo, chunksize=2)) if pool else [_one(a) for a in todo]
    out = dict(config=dict(c, seeds=[start, n], ads=c['K']**2),
               loss={p: [r['loss'][p] for r in rows] for p in c['policies']},
               hit={p: [r['hit'][p] for r in rows] for p in c['policies']})
    (HERE/'resultados').mkdir(exist_ok=True)
    (HERE/f'resultados/{name}.json').write_text(json.dumps(out)+'\n')


if __name__ == '__main__':
    t0 = time.perf_counter()
    with ProcessPoolExecutor(4) as pool:
        for name in sys.argv[1:] or STUDIES:
            t = time.perf_counter()
            run(name, pool)
            print(name, f'{time.perf_counter()-t:.0f} s', flush=True)
    print(f'{time.perf_counter()-t0:.0f} s')
