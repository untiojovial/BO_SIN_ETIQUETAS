"""Noiseless three-arm Bayesian result and a seeded Monte Carlo cross-check."""
from math import sqrt,pi
import numpy as np


def run():
    N=120000
    seed=4027
    f=np.random.default_rng(seed).standard_normal((N,3))
    x,y,z=f.T
    h=np.array([1.,-1.,1.])/sqrt(3)
    proj=np.eye(3)-np.outer(h,h)
    mu=f@proj
    one=np.stack(((x+y)/2,(x+y)/2,np.zeros(N)),axis=1)
    bag1=np.sort(f[:,[0,1]],axis=1)
    bag2=np.sort(f[:,[1,2]],axis=1)
    common=bag1[:,0]==bag2[:,0]
    common |= bag1[:,0]==bag2[:,1]
    center=np.where(common,bag1[:,0],bag1[:,1])
    recovered=np.stack((bag1.sum(1)-center,center,bag2.sum(1)-center),1)
    np.testing.assert_allclose(recovered,f,atol=2e-15)
    assert (recovered.argmax(1)==f.argmax(1)).all()
    def report(gap,theory):
        mean=float(gap.mean())
        se=float(gap.std(ddof=1)/sqrt(N))
        assert abs(mean-theory)<=6*se+1e-14
        return dict(exact=theory,mc=mean,se=se)
    row=np.arange(N)
    opt=f.max(1)
    return dict(n=N,seed=seed,one_both=report(opt-f[row,one.argmax(1)],1/sqrt(pi)),
                two_sum=report(opt-f[row,mu.argmax(1)],(1-1/sqrt(3))/sqrt(pi)),
                two_bag=report(opt-f[row,recovered.argmax(1)],0.))


if __name__=='__main__':
    import json
    print(json.dumps(run(),indent=2))
