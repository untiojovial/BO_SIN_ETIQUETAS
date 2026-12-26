"""Last audit: documents against stored results, seeds, registered code, citations, links and a second analysis.

    python -B fases/auditoria_final.py [--git REPOSITORY] [--rerun]

Every decimal number in the reports must be rendered here from a results file or listed below with its source.
The contrasts are recomputed from the raw blocks without analisis.py.
"""
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import argparse, hashlib, json, math, re, subprocess, sys
import numpy as np
from scipy.stats import t as student

HERE = Path(__file__).resolve().parent
load = lambda p: json.loads((HERE/p).read_text())
R, C, Z = load('fase5/resultados/resumen.json'), load('fase4/resultados/calibracion.json'), load('fase6/resultados/resumen.json')
A2, B2, C2, D2, F2, G2, H2 = (load(f'fase2/resultados/{n}.json') for n in (
    'a_nulidad', 'b_tasas', 'c_alfabeto', 'd_bit_dirigido', 'f_certificados', 'g_presupuesto', 'h_fiabilidad'))
E2, FIG = load('fase2/resultados/e_tramos.json'), load('articulo/figuras/datos.json')
FAILED = []


def check(name, ok, detail=''):
    print(('OK  ' if ok else 'MAL ')+name+(f': {detail}' if detail else ''))
    if not ok:
        FAILED.append(name)


def n(x, d, plus=False):
    s = str(abs(Decimal(repr(float(x)))).quantize(Decimal(1).scaleb(-d), ROUND_HALF_UP)).replace('.', ',')
    zero = not re.search('[1-9]', s)
    return ('−' if x < 0 and not zero else '+' if plus and not zero else '')+s


def iv(v, d):
    return f'[{n(v[0], d)}, {n(v[1], d)}]'


def ci(c, d, plus=False, sep=' '):
    return n(c['diff'], d, plus)+sep+iv(c['interval'], d)


def row(c, d, plus=False):
    return ci(c, d, plus, ' | ')


def fall(c, d):
    return f"{n(-c['diff'], d)} [{n(-c['interval'][1], d)}, {n(-c['interval'][0], d)}]"


def fig(k):
    v = FIG['figure4'][k]
    return dict(diff=v[0], interval=v[1:])


# ---------------------------------------------------------------- rendered numbers
P40, P400, S, T, X = R['literal']['primary'], R['ampliacion']['primary'], R['ampliacion']['secondary'], FIG['exploratory'], R['axisforge']
GP, TAB, RB = R['gp']['contrasts'], R['ampliacion']['table'], R['robustness']


def fase5():
    out = [row(P40, 4), row(P400, 4), iv(P400['interval_97_5'], 4), fall(P400['error'], 4)]
    out += [row(S['ocasional - rotacion'], 4), row(S['KG - rafaga'], 4, True), row(S['error: KG - rotacion'], 4),
            row(S['conjunta - pack16'], 4), row(S['pack16 - rafaga'], 4), row(S['presupuesto - pack16'], 4)]
    names = dict(completas='etiquetas siempre', conjunta='conjunta', ocasional='ocasional', pack16='pack16', rafaga='ráfaga',
                 rotacion='rotación', parejas='parejas', bit_azar='bit al azar', ninguna='ninguna')
    out += [f"| {v} | {TAB[k]['bits']:.0f} | {n(TAB[k]['loss'], 4)} | {n(100*TAB[k]['hit'], 1)} %" for k, v in names.items()]
    out += [f"{n(TAB['presupuesto']['bits'], 1)} (+ hasta 120 de calendario) | {n(TAB['presupuesto']['loss'], 4)} | {n(100*TAB['presupuesto']['hit'], 1)} %",
            f"| KG | 24 (+ 96 de calendario) | {n(TAB['KG']['loss'], 4)} | {n(100*TAB['KG']['hit'], 1)} %"]
    out += [ci(T['conjunta - presupuesto'], 4), ci(T['ocasional - pack16'], 4)]
    for label, k in (('δ = 0,25', 'delta_0.25'), ('δ = 1', 'delta_1'), ('δ = 2', 'delta_2'), ('5 % de bits erróneos, conocido', 'error_5_conocido'),
                     ('5 %, ignorado', 'error_5_ignorado'), ('15 %, conocido', 'error_15_conocido'), ('15 %, ignorado', 'error_15_ignorado'),
                     ('multiconjunto desconocido', 'multiconjunto_desconocido')):
        out += [f'| {label} | '+ci(RB[k]['primary'], 3), ci(fig(k+':ocasional'), 3, True)]
    out += [ci(GP['lote+rotacion - azar+rotacion'], 3), ci(GP['KG_conjunto - lote+rotacion'], 3), ci(GP['ocasional - lote+rotacion'], 3),
            ci(X['contrasts']['KG - rotacion'], 3), ci(X['contrasts']['ocasional - rotacion'], 3), f'solo el {100*.85**5:.0f} %']
    return out


def fase4(rerun):
    out = []
    for g, label in (('un_bit', 'un bit'), ('sin_mensaje', 'sin mensaje')):
        for k in ('32', '128', '512'):
            v = C[g][k]
            out.append(f"| {label} | {k} | {n(v['mean_error'], 3)} | {n(v['kg_error'], 3)} | {n(100*v['same_choice'], 1)} % | "
                       f"{n(v['value_lost'], 4)} | {n(v['rank_p_value'], 2)} |")
    out.append(f"p mínimo {n(min(v['rank_p_value'] for g in ('un_bit', 'sin_mensaje') for v in C[g].values()), 2)}")
    # Milliseconds depend on the machine and the moment. After a rerun they cannot match the text.
    for k in () if rerun else ('32', '128', '512'):
        out.append(f"| {k} | {1000*C['cost'][k]['seconds_per_decision']:.0f} ms |")
    return out+[f"{n(C['cost']['32']['peak_megabytes'], 1)} MB", f"{n(C['cost']['128']['peak_megabytes'], 1)} MB",
                f"{n(C['cost']['32']['state_kilobytes'], 1)} kB"]


def fase1():
    return [ci(P40, 4), ci(P400, 4), ci(S['KG - rafaga'], 4, True), ci(S['pack16 - rafaga'], 4), fall(T['ocasional - KG'], 3),
            n(F2['optimal_order_test']['errors']['20']['likelihood_ratio'], 4),
            ci(Z['referencia']['contrasts']['sueltos_rotan - cuatro_cifras'], 4)]


def informe():
    return [ci(P400, 4), n(P40['interval'][1], 4), ci(GP['KG_conjunto - lote+rotacion'], 3), ci(X['contrasts']['KG - rotacion'], 3),
            *(ci(Z['referencia']['contrasts'][k], 4) for k in ('sueltos_rotan - cuatro_cifras', 'grupos_rotan - fijos'))]


def fase2():
    before = {v['delta']: v for v in B2['before_repair']}
    half, order = before[.5], F2['order_bit']['error_enclosure']
    kl = C2['kl_expansion']['ratio_to_quadratic_term']
    soft = G2['soft_messages']['4']
    bad = H2['miscalibration']['decoders']
    enclosure = next(k for k in F2['parity']['enclosure'])
    return [n(half['kl'], 7), n(half['kl_cap'], 7), n(B2['after_repair']['errors']['15']['sum_rule'], 4),
            n(B2['after_repair']['errors']['14']['likelihood_ratio'], 4), n(C2['random_channels']['largest_fraction_of_bound'], 1),
            f"{n(kl['0.2'], 3)}, {n(kl['0.1'], 3)} y {n(kl['0.05'], 4)}", n(C2['leaking_recorder']['trace_when_values_are_read'], 3),
            n(C2['leaking_recorder']['bound_for_blind_recorder'], 1), enclosure[:16].replace('.', ',').replace('1055838', '1 055 838'),
            n(float(order['20'][0]), 10), n(float(order['21'][0]), 10), n(1e7*F2['numerical_kl']['parity']['kl'], 2)+'·10⁻⁷',
            n(1e6*float(F2['parity']['kl_cap']), 2)+'·10⁻⁶', n(F2['numerical_kl']['parity']['clt_size_of_optimal_test']/1e6, 1)+' millones',
            n(soft['per_bit'], 3)+' por bit', 'frente a '+n(soft['full_label_per_bit'], 3),
            *(n(v['ratio'], 3)+f' con m = {v["m"]}' for v in D2['staircases'] if v['m'] in (4,)),
            n(D2['staircases'][-1]['ratio'], 3)+' con m = 12',
            '≤ '+n(E2['certificates']['7'][3]['excess']+.00005, 4), '≤ '+n(E2['certificates']['8'][3]['excess']+.00005, 4)], bad


ADS = dict(fijos='grupos fijos', grupos_rotan='grupos que rotan', grupos_adaptan='grupos adaptativos', solo_k='solo K anuncios',
           sueltos_rotan='sueltos por turnos', sueltos_adaptan='sueltos, Thompson', cuatro_cifras='identificador completo')
SETTINGS = dict(referencia='referencia', demanda_variable='demanda distinta en cada ronda', volumen_bajo='volumen a la cuarta parte',
                retraso_conocido='25 % con retraso, modelado', retraso_ignorado='25 % con retraso, ignorado', escala_real='97 etiquetas y 9 409 anuncios')
SETTINGS.update({f'cv_{v}': f"variación entre anuncios {v.replace('.', ',')}" for v in ('0.15', '0.6', '1', '2')})


def fase6():
    """Whole rows, so that a right number in the wrong row is also caught."""
    z = Z['referencia']
    main, control = z['contrasts']['sueltos_rotan - grupos_rotan'], 'sueltos_rotan - cuatro_cifras'
    out = [f"| {ADS[p]} | {n(t['loss'], 4)} {iv(t['interval'], 4)} | {n(100*t['hit'], 1)} % |" for p, t in z['table'].items()]
    out += [f"| {ADS[a]} − {ADS[b]} | {ci(z['contrasts'][f'{a} - {b}'], 4, True)} |" for a, b in (k.split(' - ') for k in z['contrasts'] if 'p_holm' in z['contrasts'][k])]
    out += [ci(main, 4)]
    for k, label in SETTINGS.items():
        c, t = Z[k]['contrasts'], Z[k]['table']
        cell = lambda name: ci(c[name], 3, True) if name in c else '—'
        out.append(f"| {label} | {n(t['grupos_rotan']['loss'], 3)} | {n(t['sueltos_rotan']['loss'], 3)} | {cell('grupos_rotan - fijos')} | "
                   f"{cell('sueltos_adaptan - sueltos_rotan')} | {cell(control)} |")
    return out


# Numbers that are not results: design values, thresholds, and figures quoted from the PDF (page given).
TYPED = {
    'fase5/RESULTADOS.md': {'0,02': 'margin', '97,5': 'level', '0,001': 'threshold', '−0,0096 [−0,0208, 0,0016]': 'PDF p. 28',
                            '0,5': 'grid of the cost curve', '0,25': 'condition'},
    'fase4/README.md': {'0,01': 'rounded from 0,0100'},
    'fase1/AFIRMACIONES.md': {'0,129': 'PDF p. 15', '0,155': 'PDF p. 15', '0,5': 'design', '0,428': 'PDF p. 24', '0,469': 'PDF p. 24',
                              '[−0,109, 0,029]': 'PDF p. 24', '−0,0344 [−0,0553, −0,0142]': 'PDF p. 28', '0,345': 'PDF p. 28', '0,433': 'PDF p. 28',
                              '0,0096 [−0,0208, 0,0016]': 'PDF p. 28', '0,02': 'margin', '0,0003': 'Monte Carlo error, 640000 draws',
                              '0,12916': 'nota 1', '0,12926': 'nota 1'},
    'INFORME.md': {'−0,02': 'margin', '0,02': 'margin'},
    'fase2/REVISION_MATEMATICA.md': {'0,0003': 'Monte Carlo error', '0,5': 'design', '0,2': 'design', '0,1': 'design', '0,05': 'design',
                                     '0,25': 'grid', '0,50': 'grid', '0,75': 'grid', '1,00': 'grid', '2,2': 'cycle type', '3,2': 'cycle type', '2,75': 'exact slope'},
    'fase6/RESULTADOS.md': {'0,02': 'margin', '0,001': 'threshold', '0,3': 'design', '0,15': 'design', '0,6': 'design', '0,25': 'design'},
    'fase6/CASO_REAL.md': {'6,64': 'log2(100)'}}
DECIMAL = re.compile(r'(?<![\d./])[−+]?\d+,\d+')


def documents(rerun):
    second, bad = fase2()
    rendered = {'fase5/RESULTADOS.md': fase5(), 'fase4/README.md': fase4(rerun), 'fase1/AFIRMACIONES.md': fase1(), 'INFORME.md': informe(),
                'fase2/REVISION_MATEMATICA.md': second+[n(v, 3) for v in _numbers(bad)]+[n(v, 2) for v in _numbers(H2['crossover'])],
                'fase6/RESULTADOS.md': fase6(), 'fase6/CASO_REAL.md': []}
    for doc, strings in rendered.items():
        path = HERE/doc
        if not path.exists():
            check(doc, False, 'no existe')
            continue
        text = re.sub(r'\n(?!\n|\||#|-)', ' ', path.read_text())                 # join wrapped lines
        text = re.sub(r'\*\*|`[^`]*`', '', text)
        text = re.sub(r'  +', ' ', text)
        text = re.sub(r'\{[^{}]*\}|\([−\d]+(,[−\d]+){2,}\)', '', text)               # sets and integer tuples
        total = len(DECIMAL.findall(text))
        missing = [s for s in strings if s not in text] if 'REVISION' not in doc else []         # there, membership only
        for s in sorted(strings+list(TYPED[doc]), key=len, reverse=True):
            text = re.sub(r'(?<![\d,])'+re.escape(s)+r'(?!\d)', '·', text)
        left = DECIMAL.findall(text)
        check(doc, not missing and not left, f'{total} decimales' if not missing and not left else f'faltan {missing[:4]}, sin origen {left[:12]}')


def _numbers(x):
    if isinstance(x, dict):
        for v in x.values():
            yield from _numbers(v)
    elif isinstance(x, list):
        for v in x:
            yield from _numbers(v)
    elif isinstance(x, float):
        yield x


# ---------------------------------------------------------------- the rest
def second_analysis():
    """Paired differences from the raw blocks: t interval and exact Holm, written without analisis.py."""
    def diff(a, b):
        d = np.asarray(a, float)-np.asarray(b, float)
        half = student.ppf(.975, len(d)-1)*d.std(ddof=1)/math.sqrt(len(d))
        return d.mean(), d.mean()-half, d.mean()+half
    worst = 0.
    cases = [(f'fase5/resultados/{k}.json', 'final_loss', 'KG', 'rotacion', R[k]['primary']) for k in ('literal', 'ampliacion')]
    cases += [('fase5/resultados/ampliacion.json', 'final_loss', *k.split(' - '), v) for k, v in S.items() if ':' not in k]
    cases += [(f'fase6/resultados/{s}.json', 'loss', *k.split(' - '), v) for s, x in Z.items() for k, v in x['contrasts'].items()]
    for path, key, a, b, stored in cases:
        x = load(path)[key]
        m, lo, hi = diff(x[a], x[b])
        assert abs(m-stored['diff']) < 1e-12
        if hi > lo:
            worst = max(worst, abs(lo-stored['interval'][0])/(hi-lo), abs(hi-stored['interval'][1])/(hi-lo))
        assert (hi < -.02) == (stored['interval'][1] < -.02) or min(abs(hi+.02), abs(stored['interval'][1]+.02)) < .003, (path, a, b)
    check('segundo análisis', worst < .12, f'{len(cases)} contrastes; los intervalos t y percentil difieren como mucho en un {100*worst:.0f} % de su anchura')


def seeds():
    """Every block seed range used in the studies, from the stored configurations."""
    spans = {}
    for f in sorted((HERE/'fase5/resultados').glob('*.json')):
        x = load(f'fase5/resultados/{f.name}')
        if 'blocks' in x and 'seeds' in x:
            spans[f.stem] = (x['seeds'][0], x['seeds'][1]+1)
            assert x['seeds'][1]-x['seeds'][0]+1 == x['blocks']
    for k, v in Z.items():
        spans['fase6/'+k] = (v['config']['seeds'][0], sum(v['config']['seeds']))
    same = [{'error_5_conocido', 'error_5_ignorado', 'error_15_conocido', 'error_15_ignorado'}, {'fase6/retraso_conocido', 'fase6/retraso_ignorado'}]
    clash = [(a, b) for a in spans for b in spans if a < b and spans[a][0] < spans[b][1] and spans[b][0] < spans[a][1]
             and not any({a, b} <= g for g in same)]
    old = any(lo < 722000 for lo, _ in spans.values())
    single = {}
    for p in [*HERE.glob('fase[456]/*.py')]:
        for name, value in re.findall(r'^([A-Z_, ]*SEED[A-Z_, ]*) = ([^#\n]*)', p.read_text(), re.M):
            for v in map(int, re.findall(r'\b\d{6}\b', value)):
                clash += [(name, v)] if v in single or any(lo <= v < hi for lo, hi in spans.values()) else []
                single[v] = name
    check('semillas', not clash and not old, f'{len(spans)} tramos y {len(single)} semillas sueltas sin solape; solo se comparten entre condiciones emparejadas' if not clash else str(clash))


def originals():
    root, bad, total = HERE.parent, [], 0
    for line in (root/'SHA256SUMS.txt').read_text().splitlines():
        if line.strip():
            digest, name = line.split(maxsplit=1)
            total += 1
            if hashlib.sha256((root/name.lstrip('*')).read_bytes()).hexdigest() != digest:
                bad.append(name)
    check('originales', not bad, f'{total} archivos con su suma SHA-256' if not bad else str(bad))


def registered(repo):
    frozen = {'7219b83': ['motor.py', 'estudio.py', 'transferencia.py', 'axisforge_tabla.py', 'analisis.py'],
              'dda97d3': ['anuncios.py', 'prueba_anuncios.py', 'teoria.py']}      # analisis.py: see 'Desviaciones'
    folder = {'7219b83': 'fases/fase5', 'dda97d3': 'fases/fase6'}
    for commit, files in frozen.items():
        changed = subprocess.run(['git', '-C', repo, 'diff', '--stat', commit, '--', *(f'{folder[commit]}/{f}' for f in files)],
                                 capture_output=True, text=True)
        check(f'código registrado {commit}', changed.returncode == 0 and not changed.stdout, changed.stdout.strip().replace('\n', '; ') or changed.stderr.strip() or 'sin cambios desde el registro')
        when = subprocess.run(['git', '-C', repo, 'log', '--format=%ct', '--diff-filter=A', '--', f'{folder[commit]}/resultados/resumen.json'],
                              capture_output=True, text=True).stdout.split()
        base = subprocess.run(['git', '-C', repo, 'show', '-s', '--format=%ct', commit], capture_output=True, text=True).stdout.strip()
        check(f'resultados posteriores a {commit}', not when or int(when[-1]) > int(base))


def citations():
    text, bib = (HERE/'articulo/manuscript.src.md').read_text(), (HERE/'articulo/referencias.bib').read_text()
    cited, listed = set(re.findall(r'(?<![\w.])@([a-z]+\d{4}[a-z]?)', text)), set(re.findall(r'^@\w+\{([^,]+),', bib, re.M))
    check('citas', cited == listed, f'{len(cited)} citadas y listadas' if cited == listed else str(cited ^ listed))
    missing = []
    for p in HERE.rglob('*.md'):
        if 'replicas' in p.parts:
            continue
        for link in re.findall(r'`((?:\.\./|fases/|fase\d/|articulo/|resultados/|figuras/)[\w./-]+\.\w+)`', p.read_text()):
            if not any((base/link).exists() for base in (p.parent, HERE, HERE.parent)) and 'replicas/' not in link:
                missing.append(f'{p.name}: {link}')
    check('archivos citados', not missing, str(missing[:6]) if missing else 'existen todos')
    leaks = [str(p.relative_to(HERE)) for p in HERE.rglob('*') if p.suffix in ('.md', '.py', '.sh', '.json', '.bib')
             and re.search(r'[\w.]+@(gmail|hotmail|outlook|yahoo)\.', p.read_text())]
    check('sin correos personales', not leaks, str(leaks) if leaks else '')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--git', help='repository used to compare the registered code')
    ap.add_argument('--rerun', action='store_true', help='the results were just regenerated: do not compare milliseconds')
    a = ap.parse_args()
    documents(a.rerun)
    second_analysis()
    seeds()
    originals()
    citations()
    if a.git:
        registered(a.git)
    sys.exit(f'fallan: {FAILED}' if FAILED else 0)
