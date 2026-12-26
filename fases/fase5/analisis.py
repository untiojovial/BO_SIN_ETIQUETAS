"""Contrasts fixed in PREREGISTRO.md, computed from the stored blocks. Writes resumen.json."""
from pathlib import Path
import json, math
import numpy as np
from scipy.stats import t as student

HERE = Path(__file__).resolve().parent
RES = HERE/'resultados'
MARGIN, RESAMPLES, BOOT_SEED = .02, 20000, 960000
NAMES = ['ninguna', 'bit_azar', 'parejas', 'rotacion', 'KG', 'rafaga', 'pack16', 'ocasional', 'presupuesto',
         'conjunta', 'completas']


def load(name):
    return json.loads((RES/f'{name}.json').read_text())


def interval(d, level=.95, seed=BOOT_SEED):
    """Percentile interval, whole blocks resampled."""
    d = np.asarray(d, float)
    i = np.random.default_rng(seed).integers(len(d), size=(RESAMPLES, len(d)))
    return np.quantile(d[i].mean(1), [(1-level)/2, (1+level)/2]).tolist()


def contrast(a, b, seed=BOOT_SEED):
    d = np.asarray(a, float)-np.asarray(b, float)
    se = d.std(ddof=1)/math.sqrt(len(d))
    return dict(diff=float(d.mean()), se=float(se), interval=interval(d, seed=seed), blocks=len(d),
                p=float(2*student.sf(abs(d.mean())/se, len(d)-1)) if se > 0 else 1.)


def verdict(c):
    lo, hi = c['interval']
    if hi < -MARGIN:
        return 'mejora práctica'
    if -MARGIN < lo and hi < MARGIN:
        return 'equivalentes dentro del margen'
    if hi < 0:
        return 'diferencia estadística sin alcanzar el margen'
    return 'no concluyente'


def primary(x):
    n = x['histories_per_block']
    c = contrast(x['final_loss']['KG'], x['final_loss']['rotacion'])
    c.update(verdict=verdict(c), interval_97_5=interval(
        np.subtract(x['final_loss']['KG'], x['final_loss']['rotacion']), .975))
    c['error'] = contrast(-np.array(x['hits']['KG'])/n, -np.array(x['hits']['rotacion'])/n)
    return c


def table(x):
    n = x['histories_per_block']
    out = {}
    for p in x['final_loss']:
        v, h = np.array(x['final_loss'][p]), np.array(x['hits'][p])/n
        out[p] = dict(loss=float(v.mean()), interval=interval(v), hit=float(h.mean()), bits=x['message_bits'][p])
    return out


def holm(rows):
    order, worst = sorted(rows, key=lambda k: rows[k]['p']), 0.
    for i, k in enumerate(order):
        worst = max(worst, min(1., (len(rows)-i)*rows[k]['p']))
        rows[k]['p_holm'] = worst
    return rows


def cost_curve(x, budget=96., prices=(0, .1, .25, .5, 1, 2, 4, 8, 16)):
    """Fixed budget in units of one reading. A policy stops when it cannot pay a round.
    'price' is the cost of one stored bit relative to one reading."""
    per_round = dict(ninguna=(0, 0), rotacion=(1, 0), KG=(1, 0), KG_calendario=(1, 4), ocasional=(1, 0), completas=(5, 0))
    out = {}
    for p, (b, cal) in per_round.items():
        src, row = p.split('_')[0], []
        for c in prices:
            T = min(x['rounds'], int((budget+1e-9)//(4+c*(b+cal))))
            L, s = x['mean_path'][src], x['path_se'][src]
            row.append(dict(price=c, rounds=T, loss=L[T-1], se=s[T-1]))
        out[p] = row
    return out


def main():
    lit, big = load('literal'), load('ampliacion')
    n = big['histories_per_block']
    L = big['final_loss']
    second = holm({
        'pack16 - rafaga': contrast(L['pack16'], L['rafaga']),
        'KG - rafaga': contrast(L['KG'], L['rafaga']),
        'ocasional - rotacion': contrast(L['ocasional'], L['rotacion']),
        'presupuesto - pack16': contrast(L['presupuesto'], L['pack16']),
        'conjunta - pack16': contrast(L['conjunta'], L['pack16']),
        'error: KG - rotacion': contrast(-np.array(big['hits']['KG'])/n, -np.array(big['hits']['rotacion'])/n)})
    out = dict(margin=MARGIN, literal=dict(primary=primary(lit), table=table(lit)),
               ampliacion=dict(primary=primary(big), secondary=second, table=table(big)),
               cost_curve=cost_curve(big), robustness={})
    for f in ('delta_0.25', 'delta_1', 'delta_2', 'error_5_conocido', 'error_5_ignorado', 'error_15_conocido',
              'error_15_ignorado', 'multiconjunto_desconocido'):
        x = load(f)
        out['robustness'][f] = dict(primary=primary(x), table=table(x))
    for f in (5, 15):
        a, b = load(f'error_{f}_conocido'), load(f'error_{f}_ignorado')
        out['robustness'][f'coste_de_ignorar_{f}'] = {
            p: contrast(b['final_loss'][p], a['final_loss'][p]) for p in ('rotacion', 'KG', 'pack16', 'completas')}
    x = load('transferencia')
    G = {p: v['final_loss'] for p, v in x['gp'].items()}
    out['gp'] = dict(table={p: dict(loss=float(np.mean(v)), interval=interval(v), hit=float(np.sum(x['gp'][p]['hits'])/320),
                                    bits=x['gp'][p]['message_bits'], seconds_per_question=x['gp'][p]['seconds_per_question'])
                            for p, v in G.items()},
                     contrasts={f'{a} - {b}': contrast(G[a], G[b]) for a, b in (
                         ('KG_conjunto', 'lote+rotacion'), ('lote+rotacion', 'azar+rotacion'), ('lote+rotacion', 'ninguna'),
                         ('ocasional', 'lote+rotacion'), ('completas', 'lote+rotacion'))})
    out['functions'] = {k: {p: dict(loss=float(np.mean(v['losses'])), se=float(np.std(v['losses'], ddof=1)/len(v['losses'])**.5),
                                    hits=v['hits']) for p, v in r.items()} for k, r in x['functions'].items()}
    f = RES/'axisforge_tabla.json'
    if f.exists():
        x = json.loads(f.read_text())
        A = x['final_loss']
        q = student.ppf(.975, len(A['KG'])-1)
        rows = {}
        for a, b in (('KG', 'rotacion'), ('rafaga', 'rotacion'), ('pack16', 'rafaga'), ('ocasional', 'rotacion'),
                     ('completas', 'rotacion'), ('rotacion', 'ninguna')):
            d = np.subtract(A[a], A[b])
            se = d.std(ddof=1)/math.sqrt(len(d))
            rows[f'{a} - {b}'] = dict(diff=float(d.mean()), interval=[float(d.mean()-q*se), float(d.mean()+q*se)],
                                      better=int((d < -1e-12).sum()), worse=int((d > 1e-12).sum()), units=len(d))
        out['axisforge'] = dict(kind=x['kind'], noise=x['noise'], prior_sd=x['prior_sd'],
                                table={p: dict(loss=float(np.mean(v)), hit=float(np.mean(x['hit'][p])),
                                               bits=x['message_bits'][p]) for p, v in A.items()}, contrasts=rows, costs=x['costs'])
    (RES/'resumen.json').write_text(json.dumps(out, indent=1, ensure_ascii=False)+'\n')
    return out


if __name__ == '__main__':
    r = main()
    show = lambda c: f"{c['diff']:+.4f} [{c['interval'][0]:+.4f}, {c['interval'][1]:+.4f}]"
    for k in ('literal', 'ampliacion'):
        print(k, show(r[k]['primary']), r[k]['primary']['verdict'], '| error', show(r[k]['primary']['error']))
    for k, c in r['ampliacion']['secondary'].items():
        print(f'  {k}: {show(c)} p Holm {c["p_holm"]:.2g}')
    for p, v in r['ampliacion']['table'].items():
        print(f"  {p:12s} {v['bits']:6.1f} bits  pérdida {v['loss']:.4f}  acierto {v['hit']:.4f}")
    for k, v in r['robustness'].items():
        if 'primary' in v:
            print(k, show(v['primary']), v['primary']['verdict'], {p: round(x['loss'], 3) for p, x in v['table'].items()})
        else:
            print(k, {p: show(c) for p, c in v.items()})
    print('GP', {p: round(v['loss'], 3) for p, v in r['gp']['table'].items()})
    for k, c in r['gp']['contrasts'].items():
        print('  ', k, show(c))
    if 'axisforge' in r:
        print('AxisForge', {p: round(v['loss'], 3) for p, v in r['axisforge']['table'].items()})
        for k, c in r['axisforge']['contrasts'].items():
            print('  ', k, show(c), c['better'], c['worse'])
