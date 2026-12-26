"""Phase 1. Reproduce the baseline package without touching it.

    python -B fases/fase1/replica.py [--axis PATH] [--out DIR]

Each call writes to a new directory. The eight reference JSON files are made read-only,
hashed before and after, and regenerated copies are compared leaf by leaf. A mismatch is
reported with the first field that differs; seeds and references are never adjusted.
"""
import argparse, datetime, hashlib, json, math, os, platform, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JOBS = ['design', 'two', 'metadata', 'bit_bo', 'replay', 'pilot', 'budget', 'blocks']
# Child program: regenerate one reference with the original module, print JSON to stdout.
CHILD = r"""
import sys, json
sys.path.insert(0, sys.argv[1])
key, axis = sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else '')
from pathlib import Path
if key == 'replay':
    import replay
    scores = (replay.aggregate(Path(axis)/replay.PATH) if axis else
              json.loads((Path(sys.argv[1]).parent/'results/replay.json').read_text())['means'])
    data = replay.run(scores)
elif key == 'pilot':
    import pilot, gaussian
    data = pilot.run(gaussian.reference(Path(axis)/'axisforge_bo') if axis else None)
else:
    data = __import__({'two': 'two_rounds'}.get(key, key)).run()
json.dump(data, sys.stdout, allow_nan=False)
"""
ENV = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')


def digests():
    want = dict(reversed(l.split()) for l in (ROOT/'SHA256SUMS.txt').read_text().splitlines())
    return {f: hashlib.sha256((ROOT/f).read_bytes()).hexdigest() == h for f, h in want.items()}


def leaves(x, path=''):
    if isinstance(x, dict):
        for k in x:
            yield from leaves(x[k], f'{path}/{k}')
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f'{path}/{i}')
    else:
        yield path, x


def compare(new, ref):
    """Count leaves, exact matches and the first leaf that is not equal within 3e-9."""
    a, b = list(leaves(new)), list(leaves(ref))
    out = dict(leaves=len(b), exact=0, worst_relative=0., first_failure=None)
    if [p for p, _ in a] != [p for p, _ in b]:
        return dict(out, first_failure='different structure')
    for (p, u), (_, v) in zip(a, b):
        if u == v and type(u) is type(v):
            out['exact'] += 1
            continue
        numeric = all(isinstance(t, (int, float)) and not isinstance(t, bool) for t in (u, v))
        rel = abs(u-v)/max(abs(v), 5e-324) if numeric else math.inf
        if numeric:
            out['worst_relative'] = max(out['worst_relative'], rel)
        if rel > 3e-9 and out['first_failure'] is None:
            out['first_failure'] = dict(field=p, new=u, reference=v)
    return out


def call(cmd):
    t = time.perf_counter()
    r = subprocess.run(cmd, cwd=ROOT, env=ENV, capture_output=True, text=True)
    return r, round(time.perf_counter()-t, 2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--axis', help='checkout of AXISFORGE3D at the pinned commit')
    ap.add_argument('--out', help='parent directory for replicas')
    a = ap.parse_args()
    now = datetime.datetime.now(datetime.timezone.utc)
    out = Path(a.out or ROOT/'fases/fase1/replicas')/now.strftime('%Y%m%dT%H%M%SZ')
    out.mkdir(parents=True)
    for p in (ROOT/'results').glob('*.json'):
        p.chmod(0o444)
    before = digests()
    versions = {p: __import__(p).__version__ for p in ('numpy', 'scipy', 'mpmath')}
    rep = dict(utc=now.isoformat(timespec='seconds'), python=platform.python_version(),
               reference_python='3.12.16', platform=platform.platform(), cpus=os.cpu_count(),
               packages=versions, threads_per_process=1, timing='measured with up to 4 processes at once', files_match_sha256=before, commands=[], data={})
    seeds = dict(two=4027, pilot=26122026, bit_bo=92612, blocks='721000-721039', bootstrap=8119)
    rep['seeds'] = seeds
    py = [sys.executable, '-B']
    runs = [('checks', py+['src/checks.py']), ('verify_local', py+['src/verify.py'])]
    if a.axis:
        runs.append(('verify_axisforge', py+['src/verify.py', str(Path(a.axis).resolve())]))
    # Independent single-threaded processes, at most one per core. Longest first.
    with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        cmds = {n: pool.submit(call, c) for n, c in reversed(runs)}
        jobs = {k: pool.submit(call, py+['-c', CHILD, str(ROOT/'src'), k]+([a.axis] if a.axis else []))
                for k in sorted(JOBS, key=lambda k: k not in ('blocks', 'pilot'))}
    for name, cmd in runs:
        r, sec = cmds[name].result()
        (out/f'{name}.log').write_text(r.stdout+r.stderr, encoding='utf-8')
        tail = (r.stdout+r.stderr).strip().splitlines()[-1]
        shown = ['python' if c == sys.executable else '<axis>' if c.startswith('/') else c for c in cmd]
        rep['commands'].append(dict(name=name, args=shown, exit=r.returncode, seconds=sec,
                                    last_line=tail))
        print(name, r.returncode, sec, 's |', tail, flush=True)
    for key in JOBS:
        r, sec = jobs[key].result()
        if r.returncode:
            rep['data'][key] = dict(seconds=sec, error=r.stderr.strip().splitlines()[-1])
        else:
            (out/f'{key}.json').write_text(r.stdout, encoding='utf-8')
            ref = json.loads((ROOT/f'results/{key}.json').read_text(encoding='utf-8'))
            rep['data'][key] = dict(seconds=sec, **compare(json.loads(r.stdout), ref))
        print(key, rep['data'][key], flush=True)
    rep['references_untouched'] = digests() == before and all(before.values())
    failures = [c['name'] for c in rep['commands'] if c['exit']]
    failures += [k for k, d in rep['data'].items() if d.get('error') or d.get('first_failure')]
    rep['first_failure'] = failures[0] if failures else None
    (out/'informe.json').write_text(json.dumps(rep, indent=2, ensure_ascii=False)+'\n',
                                    encoding='utf-8')
    print('informe:', out/'informe.json', '| primer fallo:', rep['first_failure'])
    return 1 if failures or not rep['references_untouched'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
