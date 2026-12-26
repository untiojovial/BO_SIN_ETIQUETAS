"""Fresh seeded extension of the pilot. This is a local check, not an external validation."""
import json
import numpy as np
from bit_bo import run as one


def run():
    seeds=list(range(721000,721040))
    blocks=[one(n=128,seed=s,with_burst=True,bootstrap=False) for s in seeds]
    means={k:np.array([np.mean(block[k]['losses']) for block in blocks]) for k in blocks[0]}
    idx=np.random.default_rng(8119).integers(40,size=(20000,40))
    metrics={}
    for name,v in means.items():
        diff=means['KG']-v
        metrics[name]=dict(loss=float(v.mean()),hit=sum(b[name]['hits'] for b in blocks)/5120,
                           diff=float(diff.mean()),se=float(diff.std(ddof=1)/np.sqrt(40)),
                           interval=np.quantile(diff[idx].mean(1),[.025,.975]).tolist())
    extra=means['pack16']-means['burst']
    comparison=dict(diff=float(extra.mean()),
                    interval=np.quantile(extra[idx].mean(1),[.025,.975]).tolist())
    return dict(pack16_minus_burst=comparison,block_seeds=seeds,reps=128,bootstrap_seed=8119,resamples=20000,
                gap_threshold=-.02,pass_primary=bool(metrics['pointer']['interval'][1]<-.02),
                metrics=metrics,blocks={str(s):b for s,b in zip(seeds,blocks)})


if __name__=='__main__':
    print(json.dumps(run(),allow_nan=False))
