"""Contrasts fixed in PREREGISTRO.md. Writes resultados/resumen.json."""
from pathlib import Path
import json, sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'fase5'))
import analisis as base

SEED = 989000
PRIMARY = ('sueltos_rotan', 'grupos_rotan')
SECONDARY = [('grupos_rotan', 'fijos'), ('sueltos_adaptan', 'sueltos_rotan'), ('sueltos_rotan', 'cuatro_cifras'),
             ('grupos_adaptan', 'grupos_rotan')]


def verdict(c):
    """Fase 5 only labelled improvements. A difference above zero gets the mirror label (added after the run)."""
    lo, hi = c['interval']
    label = base.verdict(dict(c, interval=[-hi, -lo]) if c['diff'] > 0 else c)
    return label.replace('mejora práctica', 'empeora en la práctica') if c['diff'] > 0 else label


def main():
    out = {}
    for path in sorted((HERE/'resultados').glob('*.json')):
        if path.stem in ('resumen', 'teoria'):
            continue
        x = json.loads(path.read_text())
        loss, hit = x['loss'], x['hit']
        table = {p: dict(loss=float(np.mean(v)), interval=base.interval(v, seed=SEED), hit=float(np.mean(hit[p])))
                 for p, v in loss.items()}
        pairs = {}
        for a, b in [PRIMARY]+SECONDARY+[('grupos_rotan', 'cuatro_cifras')]:
            if a in loss and b in loss:
                c = base.contrast(loss[a], loss[b], seed=SEED)
                pairs[f'{a} - {b}'] = dict(c, verdict=verdict(c))
        out[path.stem] = dict(config=x['config'], blocks=len(next(iter(loss.values()))), table=table, contrasts=pairs)
    # Holm over the four secondary contrasts of the reference study only.
    ref = out['referencia']['contrasts']
    names = sorted((f'{a} - {b}' for a, b in SECONDARY), key=lambda k: ref[k]['p'])
    worst = 0.
    for i, k in enumerate(names):
        worst = max(worst, min(1., (len(names)-i)*ref[k]['p']))
        ref[k]['p_holm'] = worst
    ref[' - '.join(PRIMARY)]['primary'] = True
    (HERE/'resultados/resumen.json').write_text(json.dumps(out, indent=1)+'\n')
    for s, v in out.items():
        print(s, v['blocks'], {p: round(t['loss'], 4) for p, t in v['table'].items()})
        for k, c in v['contrasts'].items():
            print('   ', k, f"{c['diff']:+.4f} [{c['interval'][0]:+.4f}, {c['interval'][1]:+.4f}]", c['verdict'], c.get('p_holm', ''))


if __name__ == '__main__':
    main()
