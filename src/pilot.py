"""Synthetic, paired development benchmark. Policies observe only their own feedback."""
import numpy as np
from gaussian import (PAIRS,NOISE,X,prior,start,choose,update,posterior,verify_components,
                      SITE,DIGEST)

SEED=26122026
POLICIES={'bag_kg':'bag','bag_random':'bag','sum_kg':'sum','labels_kg':'labels'}
R=384
F=64
T=6


def simulate(kind,pol,truth,noise,u,z,rnd,K):
    r=len(truth)
    state=start(K,r)
    path=[]
    rec=[]
    reg=[]
    for t in range(len(noise)):
        if pol=='bag_random':
            chosen=rnd[t]
        else:
            chosen,_=choose(state,kind,u[t],z[t])
        pairs=PAIRS[chosen]
        readings=truth[np.arange(r)[:,None],pairs]+NOISE*noise[t]
        state=update(state,pairs,readings,kind)
        means=posterior(state)
        opt=(means>=means.max(1,keepdims=True)-1e-12).argmax(1)
        gap=truth.max(1)-truth[np.arange(r),opt]
        path.append(chosen)
        rec.append(opt)
        reg.append(gap)
    return dict(actions=np.stack(path,1).tolist(),recommended=np.stack(rec,1).tolist(),
                regret=np.stack(reg,1).tolist())


def statistics(runs):
    out={}
    base=np.array(runs['bag_kg']['regret'])[:,-1]
    rng=np.random.default_rng(SEED+50)
    ii=rng.integers(len(base),size=(5000,len(base)))
    for p,v in runs.items():
        gaps=np.array(v['regret'])
        last=gaps[:,-1]
        contrast=base-last
        out[p]=dict(mean_path=gaps.mean(0).tolist(),mean=float(last.mean()),
                    se=float(last.std(ddof=1)/np.sqrt(len(last))),
                    hit=float(np.mean(last==0)),bag_minus_policy=float(contrast.mean()),
                    paired_95=np.quantile(contrast[ii].mean(1),[.025,.975]).tolist())
    return out


def run(source=None,r=R,f=F,t=T):
    K=prior(source)
    verify_components(source)
    out=dict(seed=SEED,replicates=r,fantasies=f,rounds=t,noise=NOISE,points=X.ravel().tolist(),
             pairs=PAIRS.tolist(),model_length=.24,models_url=SITE,source_sha256=DIGEST,
             cases={})
    rng=np.random.default_rng(SEED)
    values=rng.standard_normal((r,len(X)))
    noise=rng.standard_normal((t,r,2))
    u=rng.random((t,r,f))
    z=rng.standard_normal((t,r,f,2))
    rnd=rng.integers(len(PAIRS),size=(t,r))
    for case,ell in [('matched',.24),('rough',.075)]:
        truth=values@np.linalg.cholesky(prior(source,ell)).T
        runs={pol:simulate(kind,pol,truth,noise,u,z,rnd,K) for pol,kind in POLICIES.items()}
        for key in ('actions','recommended','regret'):
            np.testing.assert_array_equal(np.array(runs['bag_kg'][key])[:,0],
                                          np.array(runs['sum_kg'][key])[:,0])
        out['cases'][case]=dict(truth_length=ell,truth=truth.tolist(),runs=runs,
                                metrics=statistics(runs))
    return out


if __name__=='__main__':
    import sys,json
    from gaussian import reference
    src=reference(sys.argv[1]) if len(sys.argv)>1 else None
    data=run(src)
    print(json.dumps(data,ensure_ascii=False,allow_nan=False))
