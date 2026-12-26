"""Fill the manuscript with numbers from the results files, then make HTML and, if Chromium is present, PDF."""
from pathlib import Path
import json, re, shutil, subprocess, sys

HERE = Path(__file__).resolve().parent
load = lambda p: json.loads((HERE.parent/p).read_text())
R, C = load('fase5/resultados/resumen.json'), load('fase4/resultados/calibracion.json')
E, F = load('fase2/resultados/e_tramos.json'), load('fase2/resultados/f_certificados.json')
G, B = load('fase2/resultados/g_presupuesto.json'), load('fase2/resultados/b_tasas.json')
Z = load('fase6/resultados/resumen.json')
W, E7 = load('fase6/resultados/teoria.json'), load('fase2/resultados/i_tramo_abierto.json')
DIRECTED = load('fase2/resultados/d_bit_dirigido.json')
FIG = json.loads((HERE/'figuras/datos.json').read_text())
NAMES = {'ninguna': 'no message', 'bit_azar': 'random bit', 'parejas': 'cyclic pairs', 'rotacion': 'rotation',
         'KG': 'adaptive bit (KG)', 'rafaga': '4 full + 4 bits', 'pack16': '4 full + 16 symbols',
         'ocasional': 'occasional full labels', 'presupuesto': 'adaptive budget', 'conjunta': 'joint code, 5 rounds',
         'completas': 'full labels, always'}
FUNCTIONS = {'branin': 'Branin', 'camel6': 'six-hump camel', 'rosenbrock': 'Rosenbrock', 'himmelblau': 'Himmelblau',
             'styblinski': 'Styblinski–Tang', 'ackley': 'Ackley', 'booth': 'Booth', 'mccormick': 'McCormick'}
ADS = [('fijos', 'all', 'fixed groups'), ('grupos_rotan', 'all', 'rotating groups (affine plane)'),
       ('grupos_adaptan', 'all', 'ten ads alone, chosen by the model; the rest share one label'), ('solo_k', '11, always the same', 'one per ad'),
       ('sueltos_rotan', '11, in turns', 'one per ad'), ('sueltos_adaptan', '11, Thompson sampling', 'one per ad'),
       ('cuatro_cifras', 'all', 'full identifier, no limit')]
lit, big = R['literal']['primary'], R['ampliacion']['primary']
S, X, TIES = R['ampliacion']['secondary'], R['axisforge'], FIG['exploratory']


def f(x, d=4, up=False):
    x = float(x)
    if up:
        x += .5*10**-d
    return f'{x:.{d}f}'.replace('-', '−')


def n(x):
    return f'{int(x):,}'


def pc(x, d=1):
    return f'{100*x:.{d}f}\u00a0%'


def interval(v, d):
    return f'[{f(v[0], d)}, {f(v[1], d)}]'


def ci(c, d=4):
    return f"{f(c['diff'], d)} with 95\u00a0% interval {interval(c['interval'], d)}"


def pos(c, d=3):
    lo, hi = sorted(map(abs, c['interval']))
    return f"{abs(c['diff']):.{d}f} [{lo:.{d}f}, {hi:.{d}f}]"


def es(text):
    return text.replace(', ', '; ').replace('.', ',')


def r4(key):
    v = FIG['figure4'][key]
    return f'{f(v[0], 3)} {interval(v[1:], 3)}'


def fun(a, b):
    return sum(v[a]['loss'] < v[b]['loss'] for v in R['functions'].values())


def names_none():
    v = [FUNCTIONS[k] for k, t in R['functions'].items() if t['ninguna']['loss'] <= t['lote+rotacion']['loss']]
    return ', '.join(v[:-1])+' and '+v[-1]


def table_main():
    t = R['ampliacion']['table']
    rows = [f"| {NAMES[p]} | {v['bits']:.1f} | {f(v['loss'])} {interval(v['interval'], 4)} | {pc(v['hit'])} |"
            for p, v in sorted(t.items(), key=lambda kv: kv[1]['loss'])]
    return ('The full ranking is in Table 2.\n\n| Policy | message bits | final loss, 95 % interval | best found |\n|:---|--:|:----|--:|\n'
            + '\n'.join(rows))


def table_secondary():
    rows = []
    for k, c in sorted(S.items(), key=lambda kv: -abs(kv[1]['diff'])):
        error = k.startswith('error: ')
        a, b = (NAMES[z] for z in k.removeprefix('error: ').split(' - '))
        rows.append(f"| {a} − {b}{' (error rate)' if error else ''} | {f(c['diff'])} {interval(c['interval'], 4)} |")
    assert max(c['p_holm'] for c in S.values()) < .001
    return '| Contrast | difference, 95 % interval |\n|:-----|:---|\n'+'\n'.join(rows)


def zc(study, a, b):
    return Z[study]['contrasts'][f'{a} - {b}']


def table_ads():
    t = Z['referencia']['table']
    rows = [f"| {air} | {label} | {f(t[p]['loss'])} {interval(t[p]['interval'], 4)} | {pc(t[p]['hit'])} |" for p, air, label in ADS]
    return '| Ads on the air | Labels | loss, 95 % interval | best found |\n|:----|:------|:----|--:|\n'+'\n'.join(rows)


def check_constants(text):
    """Constants typed by hand must appear in the text and agree with the audit files."""
    from fractions import Fraction as Q
    half = next(v for v in B['before_repair'] if v['delta'] == .5)
    per_round = G['per_round_values']['4']
    table = ' | '.join(per_round[str(b)] for b in range(1, 6))
    m5 = {v['L']: Q(v['exact']) for v in E['open_strip_m5']}
    facts = {
        '1{,}055{,}838.22': f"{float(F['parity']['enclosure'][0]):.2f}" == '1055838.22',
        '**1,055,839**': F['parity']['fixed_lots'] == 1055839,
        '3.80\\times10^{-6}': f"{float(F['parity']['chi2']):.2e}" == '3.80e-06',
        '2.51\\times10^{-6}': f"{float(F['parity']['kl_cap']):.2e}" == '2.51e-06',
        '**21** batches': max(map(float, F['order_bit']['error_enclosure']['21'])) < .05 < min(map(float, F['order_bit']['error_enclosure']['20'])),
        'at least 496 batches': half['certified_floor'] == 496,
        'makes 15 enough': B['after_repair']['errors']['15']['sum_rule'] < .05,
        'gives 43/9': G['fixed_length_m4']['value'] == '43/9',
        '24 rounds gives 24/9': Q(G['fixed_length_m4']['one_bit_per_round']) == Q(24, 9),
        'reaches 46/9': G['joint_code_m4']['value'] == '46/9',
        f'| $T/3$ | {table} |': True,
        'T(L)=1+(L-5)/15': m5 and all(v == 1+Q(L-5, 15) for L, v in m5.items()),
        'all 203 partitions': E['all_partitions_m3']['set_partitions'] == 203,
        '$2^{24}$ cells': E['all_subsets_m4']['cells'] == 2**24,
        'when $m\\le6$': all(E['closed'][str(m)] for m in range(3, 7)) and not E['closed']['7'],
        '1,000 ads need at least 11 tables and 10,000 ads need 101': [(v['candidates'], v['labels'], v['rounds_to_see_every_contrast']) for v in W['deployed']] == [(1000, 100, 11), (10000, 100, 101)],
        'its trace is $K-1$': all(int(v['trace']) == len(v['sizes'])-1 for v in W['response_labels']),
        'reach both limits': all(Q(v['eigenvalue']) == Q(v['labels']-1, v['candidates']-1) and v['rounds'] == v['labels']+1 for v in W['planes']),
        'keeps the fraction $K/m$': all(Q(v['shared']) == Q(v['one_per_label'])*Q(v['labels'], v['candidates']) and Q(v['one_per_label']) == 1-Q(1, v['labels']) for v in W['exposure']),
        '3\\le m\\le12$': [v['m'] for v in DIRECTED['staircases']] == list(range(3, 13)) and all(v['ratio'] < 1 for v in DIRECTED['staircases'])}
    bad = [k for k, ok in facts.items() if not ok or k not in text]
    if bad:
        sys.exit(f'constants that do not match the audit files: {bad}')
    print(f'{len(facts)} constantes escritas a mano coinciden con las auditorías')


def fill(text):
    return re.sub(r'\{\{(.+?)\}\}', lambda m: str(eval(m[1], globals())), text)


CSS = """
@font-face { font-family: 'STIX Two Math'; src: url('fuentes/STIXTwoMath.woff2') format('woff2') }
math { font-family: 'STIX Two Math', math; font-size: 1.03em }
@page { size: A4; margin: 21mm 20mm 20mm }
html { font: 10.4pt/1.48 'Liberation Serif', 'Times New Roman', serif; color: #191919 }
body { max-width: 46em; margin: 2em auto; padding: 0 1em }
@media print { body { max-width: none; margin: 0; padding: 0 } }
h1, h2, .title, .abstract-title { font-family: 'Liberation Sans', Arial, sans-serif; line-height: 1.25; break-after: avoid }
.title { font-size: 1.65em; margin: 0 0 .5em } h1 { font-size: 1.28em; margin: 1.6em 0 .5em } h2 { font-size: 1.08em; margin: 1.3em 0 .4em }
.subtitle { margin: 0 0 .6em; color: #444 } .author, .date { margin: .1em 0; color: #444 }
.abstract { margin: 1.4em 0; padding: .1em 1.2em; border-left: 3px solid #257de0 } .abstract-title { font-weight: bold }
p { margin: .55em 0; hyphens: auto; text-align: left } li { margin: .25em 0 }
table { border-collapse: collapse; margin: .9em auto; font-size: .93em; break-inside: avoid; max-width: 100% }
th { border-bottom: 1.2px solid #191919; font-weight: 600 } td, th { padding: .16em .7em; vertical-align: top }
table tbody tr td { border-bottom: .5px solid #e2e2e2 } table { border-top: 1.2px solid #191919; border-bottom: 1.2px solid #191919 }
caption, figcaption { font-size: .92em; color: #333; text-align: left; margin: .5em 0; caption-side: bottom }
figure { margin: 1.2em 0; break-inside: avoid } figure img { width: 100%; height: auto }
code { font-size: .88em } a { color: #1d5fae; text-decoration: none; overflow-wrap: anywhere }
math[display=block] { margin: .7em 0; overflow-x: auto; overflow-y: hidden } .csl-entry { font-size: .93em; line-height: 1.4; margin: .35em 0; padding-left: 1.5em; text-indent: -1.5em }
#references { break-before: auto }
"""

PRINT = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(%s);const p=await b.newPage();
await p.goto('file://'+process.argv[1],{waitUntil:'load'});await p.pdf({path:process.argv[2],preferCSSPageSize:true,displayHeaderFooter:true,
headerTemplate:'<span></span>',footerTemplate:'<div style="width:100%%;text-align:center;font:8px sans-serif;color:#777"><span class="pageNumber"></span></div>'});
await b.close()})().catch(e=>{console.error(String(e));process.exit(1)})"""


def pandoc():
    if shutil.which('pandoc'):
        return 'pandoc'
    try:
        import pypandoc
        return pypandoc.get_pandoc_path()
    except (ImportError, OSError):
        return None


def build(source, name, bib):
    text = fill((HERE/source).read_text())
    if bib:
        check_constants(text)
    (HERE/f'{name}.md').write_text(text)
    tool = pandoc()
    if not tool:
        return print(f'{name}.md (sin pandoc no se crea el HTML)')
    (HERE/'estilo.tmp.css').write_text(CSS)
    cmd = [tool, f'{name}.md', '-f', 'markdown-implicit_figures+implicit_figures', '-s', '--mathml', '--embed-resources', '--css', 'estilo.tmp.css', '-o', f'{name}.html']
    if bib:
        cmd += ['--citeproc', '--bibliography', 'referencias.bib', '-M', 'link-citations=true']
    done = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True)
    (HERE/'estilo.tmp.css').unlink()
    if done.returncode or 'WARNING' in done.stderr:
        sys.exit(done.stderr)
    if not shutil.which('node'):
        return print(f'{name}.html (sin node no se crea el PDF)')
    done = subprocess.run(['node', '-e', PRINT % '{}', str(HERE/f'{name}.html'), str(HERE/f'{name}.pdf')], cwd=HERE, capture_output=True, text=True)
    print(f'{name}.pdf' if done.returncode == 0 else f'{name}.html (sin PDF: {done.stderr.strip()[:200]})')


if __name__ == '__main__':
    build('manuscript.src.md', 'manuscript', True)
    if (HERE/'resumen.src.md').exists():
        build('resumen.src.md', 'resumen_es', False)
