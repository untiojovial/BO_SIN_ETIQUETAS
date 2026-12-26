"""Exact Gaussian mixture for unordered pairs. Independent histories in axis 0."""
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path
import hashlib
from itertools import product
import numpy as np
from scipy.special import logsumexp

COMMIT="80013bcb260dbbb6e6b620f115a441e8cc020015"
DIGEST="075b468e050b4ea91ff9cdb104832edb0a7bc96a7a80c876c52ac2af00034dd2"
SITE="https://github.com/untiojovial/AXISFORGE3D/blob/"+COMMIT+"/axisforge_bo/models.py"
X=np.linspace(0,1,6)[:,None]
PAIRS=np.array([(0,1),(1,2),(2,3),(3,4),(4,5),(0,2)])
NOISE=.55


def reference(folder):
    p=Path(folder)/"models.py"
    if hashlib.sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest()!=DIGEST:
        raise ValueError('Unexpected models.py. See README for the pinned commit.')
    spec=spec_from_file_location("axisforge_reference",p)
    source=module_from_spec(spec)
    spec.loader.exec_module(source)
    return source


def prior(source=None,ell=.24):
    z=np.sqrt(5)*np.abs((X-X.T)/ell)
    local=(1+z+z*z/3)*np.exp(-z)
    if source is None:
        return local
    gp=source.ExactGP(source.StationaryKernel(length_scale=ell,kind='matern52'))
    mu,K=gp.predict_joint(X)
    np.testing.assert_allclose(mu,0)
    np.testing.assert_allclose(K,local,rtol=0,atol=2e-15)
    return K


def start(K,r):
    n=len(K)
    return np.zeros((r,1,n)),np.zeros((r,1)),np.tile(K,(r,1,1))


def posterior(state):
    mu,logw,_=state
    return np.einsum('rc,rcn->rn',np.exp(logw),mu)


def prep(state,pairs,kind,noise):
    mu,logw,cov=state
    H=np.eye(mu.shape[-1])[pairs]
    if kind=='sum':
        H=H.sum(-2,keepdims=True)/np.sqrt(2)
    elif kind not in ('bag','labels'):
        raise ValueError(kind)
    if H.ndim==2:
        H=np.broadcast_to(H,(len(mu),*H.shape))
    trans=H.transpose(0,2,1)
    loc=mu@trans
    cv=cov@trans
    V=H@cv+noise**2*np.eye(H.shape[1])
    inv=np.linalg.inv(V)
    gain=cv@inv
    residual=mu-loc@gain.transpose(0,2,1)
    C=cov-gain@cv.transpose(0,2,1)
    return loc,V,inv,gain,residual,(C+C.transpose(0,2,1))*.5


def branches(state,op,y,kind,lookahead):
    # y has shape (histories, futures, dimension); component covariances agree.
    loc,V,inv,gain,residual,C=op
    offsets=[]
    raw=[]
    for v in ([y,y[:,:,::-1]] if kind=='bag' else [y]):
        diff=v[:,:,None,:]-loc[:,None,:,:]
        q=np.einsum('rfci,rij,rfcj->rfc',diff,inv,diff)
        raw.append(state[1][:,None,:]-.5*q)
        offsets.append(v@gain.transpose(0,2,1))
    lw=np.stack(raw,axis=2)
    lw=lw-logsumexp(lw,axis=(2,3),keepdims=True)
    shift=np.stack(offsets,axis=2)
    if lookahead:
        p=np.exp(lw)
        return p.sum(2)@residual+np.einsum('rfk,rfkn->rfn',p.sum(3),shift)
    if y.shape[1]!=1:
        raise ValueError('one realized observation per history')
    updated=residual[:,None,:,:]+shift[:,0,:,None,:]
    return updated.reshape(len(y),-1,residual.shape[-1]),lw.reshape(len(y),-1),C


def update(state,pairs,y,kind='bag',noise=NOISE):
    op=prep(state,pairs,kind,noise)
    if kind=='sum':
        y=y.sum(1,keepdims=True)/np.sqrt(2)
    if kind=='bag':
        y=np.sort(y,axis=1)
    return branches(state,op,y[:,None,:],kind,False)


def choose(state,kind,u,z,menu=PAIRS,noise=NOISE):
    """MC one-step KG with common random numbers and a zero-mean control variate."""
    weights=np.exp(state[1])
    cdf=np.cumsum(weights,axis=1)
    cdf[:,-1]=1.
    idx=(u[:,:,None]>cdf[:,None,:]).sum(2)
    row=np.arange(len(weights))[:,None]
    incumbent=posterior(state).argmax(1)
    scores=[]
    for pair in menu:
        op=prep(state,pair,kind,noise)
        loc,V=op[:2]
        # Couple sum and bag fantasies through the same two simulated readings.
        if kind=='sum':
            Vpair=prep(state,pair,'labels',noise)[1]
            raw=z@np.linalg.cholesky(Vpair).transpose(0,2,1)
            future=loc[row,idx]+raw.sum(-1,keepdims=True)/np.sqrt(2)
        else:
            future=loc[row,idx]+z@np.linalg.cholesky(V).transpose(0,2,1)
        means=branches(state,op,future,kind,True)
        old=means[row,np.arange(u.shape[1])[None,:],incumbent[:,None]]
        scores.append((means.max(-1)-old).mean(1))
    values=np.stack(scores,axis=1)
    return (values>=values.max(1,keepdims=True)-1e-12).argmax(1),values


def verify_components(source=None):
    """Compare every association with direct conditioning. Check weights too."""
    K=prior(source)
    state=start(K,1)
    pairs=PAIRS[[2,1,5]]
    ys=np.array([[-.7,.45],[.22,.84],[-.34,.9]])
    for p,y in zip(pairs,ys):
        state=update(state,p[None,:],y[None,:])
    ix=pairs.ravel()
    Q=K[np.ix_(ix,ix)]+NOISE**2*np.eye(len(ix))
    weights=[]
    errors=[]
    for i,bits in enumerate(product((0,1),repeat=len(pairs))):
        obs=np.concatenate([y[::-1] if b else y for b,y in zip(bits[::-1],ys)])
        weights.append(-.5*obs@np.linalg.solve(Q,obs))
        if source is not None:
            k=source.StationaryKernel(length_scale=.24,kind='matern52')
            gp=source.ExactGP(k,noise_variance=NOISE**2,jitter=0).fit(X[ix],obs)
            m,C=gp.predict_joint(X)
        else:
            m=K[:,ix]@np.linalg.solve(Q,obs)
            C=K-K[:,ix]@np.linalg.solve(Q,K[ix])
        errors.append(np.max(np.abs(state[0][0,i]-m)))
        errors.append(np.max(np.abs(state[2][0]-C)))
    logw=np.asarray(weights)-logsumexp(weights)
    errors.append(np.max(np.abs(state[1][0]-logw)))
    assert max(errors)<1e-11
    return float(max(errors))
