"""Figures of the manuscript. Everything is computed here or read from the stored results."""
from itertools import permutations
from pathlib import Path
import json, math, sys
import numpy as np
from mpmath import mp, mpf, exp as mexp
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
RES, OUT = HERE.parent/'fase5/resultados', HERE/'figuras'
sys.path[:0] = [str(HERE.parent/p) for p in ('fase2', 'fase4', 'fase5')]
INK, SOFT, GRID = '#191919', '#666666', '#e7e7e7'
BLUE, ORANGE, AQUA, YELLOW = '#257de0', '#f47230', '#00b894', '#f2a600'
plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 8.5, 'axes.edgecolor': '#bdbdbd', 'axes.linewidth': .8,
    'axes.labelcolor': SOFT, 'xtick.color': SOFT, 'ytick.color': SOFT, 'text.color': INK, 'axes.titlesize': 9,
    'axes.titleweight': 'bold', 'axes.titlelocation': 'left', 'axes.spines.top': False, 'axes.spines.right': False,
    'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': .8, 'axes.axisbelow': True, 'lines.linewidth': 2,
    'lines.solid_capstyle': 'round', 'savefig.facecolor': 'white', 'svg.hashsalt': 'bo', 'legend.frameon': False})


def save(fig, name):
    fig.savefig(OUT/f'{name}.png', dpi=220, metadata={'Software': None})
    fig.savefig(OUT/f'{name}.svg', metadata={'Date': None})
    plt.close(fig)


def dot(ax, x, y, color, **k):
    return ax.plot(x, y, 'o', ms=6.5, mfc=color, mec='white', mew=1.2, **k)


def distance(m, delta, rule):
    """E_S of the squared density difference relative to the standard normal, swap of the two extremes."""
    mp.dps = 60
    x = [mpf(m-1-2*i)/(m-1) for i in range(m)]
    P = list(permutations(range(m)))
    code = {'parity': lambda p: sum(p[i] > p[j] for i in range(m) for j in range(i+1, m)) % 2,
            'order': lambda p: p.index(0) < p.index(m-1), 'labels': lambda p: p}[rule]
    d2 = mpf(delta)**2
    # x and y differ by exchanging members 0 and m-1. A signed list per message.
    groups = {}
    for p in P:
        g = groups.setdefault(code(p), [])
        g.append((1, [x[i] for i in p]))
        g.append((-1, [x[{0: m-1, m-1: 0}.get(i, i)] for i in p]))
    total = mpf(0)
    if rule == 'labels':
        s = groups.popitem()[1]
        return sum(a*b*mexp(d2*sum(u*v for u, v in zip(s1, s2))) for a, s1 in s for b, s2 in s)
    for g in groups.values():                                    # the first row is enough by symmetry
        n = len(g)//2
        table = {}
        for a, s1 in g:
            for b, s2 in g:
                k = sum(u*v for u, v in zip(s1, s2))
                table[k] = table.get(k, 0)+a*b
        total += mpf(n)/len(P)*sum(c*mexp(d2*k) for k, c in table.items())/n**2
    return total


def figure2():
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.9), layout='constrained')
    d = [2.**-k for k in np.arange(0, 4.01, .25)]
    slopes = {}
    for rule, color, label, i, shift, ha in (
            ('labels', AQUA, 'full label, order δ$^{2}$', 9, (-4, 8), 'right'),
            ('order', BLUE, 'relative order, order δ$^{2}$', 13, (0, -15), 'left'),
            ('parity', ORANGE, 'parity, order δ$^{12}$', 7, (-10, 2), 'right')):
        v = [distance(4, x, rule) for x in d]
        slopes[rule] = float(mp.log(v[-2]/v[-1], 2)*4)
        ax[0].loglog(d, [float(x) for x in v], color=color)
        ax[0].annotate(label, (d[i], float(v[i])), xytext=shift, textcoords='offset points', ha=ha, fontsize=8)
    ax[0].set(title='(a) First signal of a one-bit recorder, m = 4', xlabel='signal to noise ratio δ', ylabel='squared distance per batch')
    ramp = {3: '#84b9f3', 4: '#338ced', 5: '#0f4a96'}
    for m, color in ramp.items():
        dd = d if m < 5 else d[:13]
        v = [distance(m, x, 'parity') for x in dd]
        slopes[f'parity m={m}'] = float(mp.log(v[-2]/v[-1], 2)*4)
        ax[1].loglog(dd, [float(x) for x in v], color=color)
        ax[1].annotate(f'm = {m}, order δ$^{{{m*(m-1)}}}$', (dd[7], float(v[7])), xytext=(-10, 2) if m < 5 else (10, -6),
                       textcoords='offset points', ha='right' if m < 5 else 'left', fontsize=8)
    ax[1].set(title='(b) Parity hides more as batches grow', xlabel='signal to noise ratio δ', ylabel='squared distance per batch')
    for a in ax:
        a.set_xlim(1/18, 1.7)
        a.set_xticks([1/16, 1/8, 1/4, 1/2, 1], ['1/16', '1/8', '1/4', '1/2', '1'])
        a.minorticks_off()
    save(fig, 'fig2_first_signal')
    return slopes


def spectrum(m, L, rotating):
    """Eigenvalues of the average information on contrasts, by enumeration."""
    from sinetiquetas import position
    P = np.array(list(permutations(range(m))))
    occ = np.eye(m)[P]                                           # placement, slot, member
    G = np.zeros((m, m))
    refs = range(m) if rotating else [0]
    for r in refs:
        code = np.array(position(m, r, L).code)
        for s in range(L):
            c = occ[code == s].mean(0)-1/m
            G += (code == s).mean()*c.T@c/len(refs)
    return np.sort(np.linalg.eigvalsh(G))[1:][::-1]


def figure1():
    from e_tramos import law
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.), layout='constrained', gridspec_kw=dict(width_ratios=[1.15, 1]))
    m, rows = 5, {}
    for g, L in enumerate((2, 3, 4, 5)):
        for rotating, color, dx in ((False, ORANGE, -.2), (True, BLUE, .2)):
            v = spectrum(m, L, rotating)
            rows[f'L={L} {"rotating" if rotating else "fixed"}'] = v.round(6).tolist()
            xs = g+dx+np.linspace(-.13, .13, m-1)
            dot(ax[0], xs, v, color, label=('rotating reference' if rotating else 'fixed reference') if g == 0 else None)
    ax[0].set(title='(a) Information along the four contrasts, m = 5', xlabel='messages L', ylabel='eigenvalue of average information')
    ax[0].set_xticks(range(4), ['2', '3', '4', '5'])
    ax[0].grid(axis='x', visible=False)
    ax[0].legend(loc='upper left', handletextpad=.2)
    F = 120
    x = np.arange(1, F+1)
    exact = np.array([float(law(5, int(L))[0]) for L in x])
    old = np.minimum(np.minimum((x-1)/4, 1.5+3*x/F), 2+2*x/F)
    ax[1].fill_between(x[4:20], exact[4:20], old[4:20], color=ORANGE, alpha=.18, lw=0)
    ax[1].plot(x, old, color=ORANGE, lw=1.5, label='bounds in the project report')
    ax[1].plot(x, exact, color=BLUE, label='exact law, this paper')
    ax[1].annotate('interval left open,\nnow closed', (11, 1.55), xytext=(21, .8), fontsize=7.8, va='center',
                   arrowprops=dict(arrowstyle='-', color=SOFT, lw=.8))
    ax[1].set_xscale('log')
    ax[1].set_xticks([1, 5, 20, 60, 120], ['1', '5', '20', '60', '120'])
    ax[1].minorticks_off()
    ax[1].set(title='(b) Largest trace T(L), m = 5', xlabel='messages L (log scale)', ylabel='T(L)', ylim=(0, 4.15))
    ax[1].legend(loc='upper left')
    save(fig, 'fig1_information')
    return rows


NAMES = dict(ninguna='no message', bit_azar='random bit', parejas='cyclic pairs', rotacion='rotation', KG='adaptive bit (KG)',
             rafaga='4 full + 4 bits', pack16='4 full + 16 symbols', ocasional='occasional full labels',
             presupuesto='adaptive budget', conjunta='joint code, 5 rounds', completas='full labels, always')


def figure3():
    x = json.loads((RES/'ampliacion.json').read_text())
    r = json.loads((RES/'resumen.json').read_text())
    fig = plt.figure(figsize=(7.2, 6.), layout='constrained')
    top, bottom = fig.subfigures(2, 1, height_ratios=[1, 1.05])
    a, c = top.subplots(1, 2)
    b = bottom.subplots()
    main = (('rotacion', BLUE), ('KG', ORANGE), ('ocasional', AQUA), ('completas', YELLOW))
    t = np.arange(1, 25)
    for p, color in main:
        m, s = np.array(x['mean_path'][p]), np.array(x['path_se'][p])
        a.fill_between(t, m-1.96*s, m+1.96*s, color=color, alpha=.18, lw=0)
        a.plot(t, m, color=color, label=NAMES[p])
    a.set(title='(a) Loss along the horizon', xlabel='round', ylabel='simple loss', ylim=(0, 1.02), xlim=(1, 24))
    a.set_xticks([1, 6, 12, 18, 24])
    a.legend(loc='upper right', fontsize=7.6, labelspacing=.3)
    curve = r['cost_curve']
    q = [row['price'] for row in curve['rotacion']]
    pos = np.arange(len(q))
    for p, color, style in (('rotacion', BLUE, '-'), ('KG', ORANGE, '-'), ('KG_calendario', ORANGE, (0, (3, 2))),
                            ('ocasional', AQUA, '-'), ('completas', YELLOW, '-')):
        y = [row['loss'] for row in curve[p]]
        c.plot(pos, y, color=color, ls=style, lw=2 if style == '-' else 1.6,
               label='adaptive bit, question sent' if p == 'KG_calendario' else None)
    c.set_xticks(pos, ['0', '.1', '.25', '.5', '1', '2', '4', '8', '16'])
    c.set(title='(b) Loss at a fixed total cost', xlabel='price of one stored bit / one reading', ylabel='simple loss', ylim=(0, 1.02))
    c.legend(loc='upper left', fontsize=7.6)
    T = r['ampliacion']['table']
    order = sorted(T, key=lambda p: -T[p]['loss'])
    cal = dict(KG='+ 96', presupuesto='+ up to 120')
    for i, p in enumerate(order):
        color = dict(main).get(p, '#9c9c9c')
        lo, hi = T[p]['interval']
        b.plot([lo, hi], [i, i], color=color, lw=2)
        dot(b, T[p]['loss'], i, color)
        b.text(1.14, i, f"{T[p]['loss']:.3f}", va='center', ha='right', fontsize=8)
        b.text(1.22, i, f"{T[p]['bits']:.0f}", va='center', ha='right', fontsize=8)
        b.text(1.24, i, cal.get(p, ''), va='center', ha='left', fontsize=8, color=SOFT)
    b.set_yticks(range(len(order)), [NAMES[p] for p in order], color=INK)
    b.set(title='(c) Final loss after 96 readings, 400 blocks of 128 problems', xlabel='simple loss, 95 % block interval', xlim=(0, 1.38), ylim=(-.6, len(order)-.1))
    b.set_xticks([0, .2, .4, .6, .8, 1])
    b.grid(axis='y', visible=False)
    y = len(order)-.35
    for x0, s, ha in ((1.14, 'loss', 'right'), (1.22, 'bits', 'right'), (1.24, 'calendar', 'left')):
        b.text(x0, y, s, fontsize=7.6, color=SOFT, ha=ha, va='center')
    save(fig, 'fig3_loss_cost')


def figure4():
    r = json.loads((RES/'resumen.json').read_text())
    import analisis
    rows = [('ampliacion', 'reference, δ = 0.5 (400 blocks)'), ('delta_0.25', 'δ = 0.25'), ('delta_1', 'δ = 1'), ('delta_2', 'δ = 2'),
            ('error_5_conocido', '5 % bit errors, known'), ('error_5_ignorado', '5 % bit errors, ignored'),
            ('error_15_conocido', '15 % bit errors, known'), ('error_15_ignorado', '15 % bit errors, ignored'),
            ('multiconjunto_desconocido', 'unknown value multiset')]
    fig, ax = plt.subplots(figsize=(7.2, 3.3), layout='constrained')
    out = {}
    for i, (k, name) in enumerate(rows[::-1]):
        x = analisis.load(k)
        for p, color, dy in (('KG', ORANGE, .14), ('ocasional', AQUA, -.14)):
            c = analisis.contrast(x['final_loss'][p], x['final_loss']['rotacion'])
            out[f'{k}:{p}'] = [c['diff'], *c['interval']]
            ax.plot(c['interval'], [i+dy]*2, color=color)
            dot(ax, c['diff'], i+dy, color, label={'KG': 'adaptive bit − rotation', 'ocasional': 'occasional full labels − rotation'}[p] if i == 0 else None)
    ax.axvline(0, color='#bdbdbd', lw=.8)
    ax.axvline(-.02, color=SOFT, lw=1.5, ls=(0, (4, 3)), zorder=1)
    ax.text(-.02, len(rows)-.45, 'margin −0.02', ha='center', va='bottom', fontsize=7.6, color=SOFT,
            bbox=dict(fc='white', ec='none', pad=1))
    ax.set_yticks(range(len(rows)), [n for _, n in rows[::-1]], color=INK)
    ax.grid(axis='y', visible=False)
    ax.set(xlabel='difference in final simple loss, 95 % block interval (left is better than rotation)', ylim=(-.6, len(rows)+.05))
    fig.legend(loc='outside upper center', ncols=2, handletextpad=.2)
    save(fig, 'fig4_robustness')
    return out


def figure5():
    z = json.loads((HERE.parent/'fase6/resultados/resumen.json').read_text())
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.4), width_ratios=[1, 1.1], layout='constrained')
    rows = [('fijos', 'fixed groups', INK), ('solo_k', 'same 11 ads always', INK), ('grupos_rotan', 'rotating groups', BLUE),
            ('grupos_adaptan', 'adaptive groups', INK), ('cuatro_cifras', 'full identifier', YELLOW),
            ('sueltos_rotan', 'single ads in turns', AQUA), ('sueltos_adaptan', 'single ads, Thompson', INK)][::-1]
    t = z['referencia']['table']
    for i, (p, name, color) in enumerate(rows):
        a.plot([0, t[p]['loss']], [i, i], color=GRID, lw=3, zorder=1)
        dot(a, t[p]['loss'], i, color)
        a.text(t[p]['loss']+.018, i, f"{t[p]['loss']:.3f}", va='center', fontsize=7.8)
    a.set_yticks(range(len(rows)), [name for _, name, _ in rows], color=INK)
    a.grid(axis='y', visible=False)
    a.set(title='(a) reference setting', xlabel='loss (fraction of the best rate)', xlim=(0, .5))
    sets = [('referencia', 'reference'), ('demanda_variable', 'varying demand'), ('volumen_bajo', 'a quarter of the volume'), ('cv_0.15', 'variation 15 %'),
            ('cv_0.6', 'variation 60 %'), ('cv_1', 'variation 100 %'), ('cv_2', 'variation 200 %'), ('escala_real', '97 labels, 9,409 ads')][::-1]
    for i, (k, _) in enumerate(sets):
        for p, name, color, dy in (('grupos_rotan', 'rotating groups', BLUE, .22), ('cuatro_cifras', 'full identifier', YELLOW, 0), ('sueltos_rotan', 'single ads in turns', AQUA, -.22)):
            v = z[k]['table'][p]
            b.plot(v['interval'], [i+dy]*2, color=color)
            dot(b, v['loss'], i+dy, color, label=name if i == 0 else None)
    b.set_yticks(range(len(sets)), [name for _, name in sets], color=INK)
    b.grid(axis='y', visible=False)
    b.set(title='(b) by setting', xlabel='loss (fraction of the best rate)', xlim=(-.01, .62))
    b.legend(loc='upper right', fontsize=7.6, handletextpad=.2)
    save(fig, 'fig5_labels')


def ties():
    """Exploratory paired contrasts between policies that end close together."""
    import analisis
    loss = analisis.load('ampliacion')['final_loss']
    return {f'{a} - {b}': analisis.contrast(loss[a], loss[b]) for a, b in
            (('conjunta', 'presupuesto'), ('ocasional', 'pack16'), ('ocasional', 'KG'))}


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    data = dict(figure1_spectrum=figure1(), figure2_slopes=figure2())
    figure3()
    data['figure4'] = figure4()
    figure5()
    data['exploratory'] = ties()
    (OUT/'datos.json').write_text(json.dumps(data, indent=1)+'\n')
