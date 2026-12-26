"""Finite-prior BO over a menu of one-bit recorders. No hidden labels enter the policy."""
from itertools import permutations,combinations
import numpy as np
from budget import encoder
from scipy.special import softmax

SEED=92612
M=4
ORDER=np.array(list(permutations(range(4))))
SLOTS=ORDER.argsort(1)
PROFILES=(np.array([3,1,-1,-3])/3)[ORDER]
PAIRS=list(combinations(range(4),2))
INDEX={tuple(v):i for i,v in enumerate(ORDER)}
# Given named assignment h and slot-value assignment v, the slot-to-name map is unique.
MAP=np.array([[INDEX[tuple(h[v])] for h in SLOTS] for v in ORDER])
SIGN=np.prod([np.where(SLOTS[:,i]<SLOTS[:,j],1,-1) for i,j in PAIRS],axis=0)
BOOK=np.stack([SLOTS[:,i]<2 for i in range(4)]+
              [SLOTS[:,i]<SLOTS[:,j] for i,j in PAIRS]+[SIGN>0]).astype(float)
NAMES=['KG','pointer','cycle_pairs','fixed_pair','random_bit','parity','none','labels']


def slot_weights(y,d):
    # All permuted profiles have equal norm; the other Gaussian terms cancel.
    return softmax(d*y@PROFILES.T,axis=1)


def prob_plus(y,d,book):
    """Pr(message positive | raw slots y, named assignment h, recorder a)."""
    table=book[:,MAP].transpose(1,0,2).reshape(24,-1)
    return (slot_weights(y,d)@table).reshape(len(y),len(book),24)


def score(w,p):
    """Integrate both binary outcomes exactly, sample only the raw slots."""
    weighted=p[:,:,:,None]*PROFILES[None,None,:,:]
    pos=(w@weighted.transpose(2,0,1,3).reshape(24,-1)).reshape(len(w),len(p),p.shape[1],M)
    before=w@PROFILES
    neg=before[:,None,None,:]-pos
    current=before.max(1)[:,None]
    return (pos.max(-1)+neg.max(-1)).mean(1)-current


def choose(w,p,t):
    g=score(w,p)
    # Rotate through the numerically tied actions. This convention is part of the pilot.
    first=t%g.shape[1]
    near=g>=g.max(1,keepdims=True)-1e-12
    return (np.roll(near,-first,axis=1).argmax(1)+first)%g.shape[1]


def run(n=512,T=24,d=.5,f=64,seed=SEED,with_burst=False,bootstrap=True):
    if with_burst and T!=24:
        raise ValueError('the 24-bit comparison needs 24 rounds')
    names=NAMES+(['burst','pack16'] if with_burst else [])
    rng=np.random.default_rng(seed)
    world=rng.integers(24,size=n)
    truth=PROFILES[world]
    rows=np.arange(n)
    if with_burst:
        pack_actions=np.random.default_rng(seed+300000).integers(6,size=n)
        code=np.stack([encoder(pair) for pair in PAIRS])
    actions=np.zeros((T,n),int)
    weights={name:np.full((n,24),1/24) for name in names}
    risk={name:[] for name in names}
    correct={name:[] for name in names}
    for t in range(T):
        # Integrate fresh fantasies before observing this round.
        ysim=d*PROFILES[rng.integers(24,size=f)]+rng.normal(size=(f,M))
        p=prob_plus(ysim,d,BOOK[:10])
        actions[t]=choose(weights['KG'],p,t)
        randomcode=np.zeros(24)
        randomcode[rng.permutation(24)[:12]]=1
        book=np.vstack((BOOK,randomcode))
        # The following three lines are the measurement simulator.
        mask=rng.integers(24,size=n)
        observed_order=ORDER[mask]
        raw=d*np.take_along_axis(truth,observed_order,axis=1)+rng.normal(size=(n,M))
        response=prob_plus(raw,d,book)
        recoders={'KG':actions[t],'pointer':t%4,'cycle_pairs':4+t%6,'fixed_pair':4,
                  'parity':10,'random_bit':11}
        if with_burst and t>=20:
            recoders['burst']=t-20
        for name in names:
            if name in recoders:
                a=recoders[name]
                sent=book[a,mask]  # the only side information passed to this policy
                plus=response[rows,a]
                likelihood=np.where(sent[:,None]>0,plus,1-plus)
            elif name=='pack16' and t==23:
                sent=code[pack_actions,mask]
                possible=code[pack_actions][:,MAP]
                likelihood=np.einsum('rv,rvh->rh',slot_weights(raw,d),possible==sent[:,None,None])
            elif name=='labels' or (name in ('burst','pack16') and t in (0,5,10,15)):
                named=np.take_along_axis(raw,SLOTS[mask],axis=1)
                likelihood=slot_weights(named,d)
            else:
                likelihood=np.ones((n,24))
            w=weights[name]*likelihood
            w=w/w.sum(1,keepdims=True)
            assert np.isfinite(w).all() and (w>=0).all()
            weights[name]=w
            means=w@PROFILES
            if name in ('none','parity'):
                assert np.max(np.abs(means))<1e-12
            choice=(means>=means.max(1,keepdims=True)-1e-12).argmax(1)
            picked=truth[rows,choice]
            risk[name].append(1-picked)
            correct[name].append(picked==1)
    out=dict(seed=seed,n=n,T=T,delta=d,fantasies=f,world=world.tolist(),
             kg_actions=actions.T.tolist(),policies={})
    if not bootstrap:
        return {name:dict(losses=risk[name][-1].tolist(),hits=int(correct[name][-1].sum())) for name in names}
    idx=np.random.default_rng(seed+1).integers(n,size=(5000,n))
    for name in names:
        a=np.array(risk[name])
        diff=np.array(risk['KG'][-1])-a[-1]
        out['policies'][name]=dict(mean_path=a.mean(1).tolist(),hit_path=np.mean(correct[name],1).tolist(),
                  loss_final=a[-1].tolist(),difference=float(diff.mean()),
                  paired_95=np.quantile(diff[idx].mean(1),[.025,.975]).tolist())
    return out


if __name__=='__main__':
    import json
    print(json.dumps(run(),allow_nan=False))
