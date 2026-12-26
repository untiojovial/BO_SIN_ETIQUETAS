"""Finite-menu anonymous experiments. Small, independent mathematical checks."""
from fractions import Fraction
from itertools import combinations, permutations, product
from math import ceil, comb, exp, log, sinh, sqrt
from statistics import NormalDist
from collections import Counter
import mpmath as mp
import numpy as np
from scipy.special import roots_hermitenorm, logsumexp


def incidence(n, edges):
    M = np.zeros((len(edges), n), dtype=int)
    for i, e in enumerate(edges):
        if not e or len(set(e)) != len(e) or min(e) < 0 or max(e) >= n:
            raise ValueError('batches must contain distinct valid arm IDs')
        M[i, list(e)] = 1
    return M


def rank(A):
    a = [[Fraction(int(x)) for x in row] for row in A]
    k = 0
    for j in range(len(a[0])):
        idx = next((i for i in range(k, len(a)) if a[i][j]), None)
        if idx is None:
            continue
        a[k], a[idx] = a[idx], a[k]
        pivot = a[k][j]
        a[k] = [v / pivot for v in a[k]]
        for i in range(k+1, len(a)):
            if a[i][j]:
                s = a[i][j]
                a[i] = [u - s*v for u,v in zip(a[i], a[k])]
        k += 1
        if k == len(a):
            break
    return k


def separating(A):
    return bool(np.all(A.sum(0)>0) and len({tuple(c) for c in A.T})==A.shape[1])


def family(r, padded=False):
    """The two profiles are z and -z. Fillers, when used, have value zero."""
    if r < 1:
        raise ValueError('r must be positive')
    m = 2*r + 1
    c = np.cos(2*np.pi*np.arange(m)/m)
    z = np.r_[c,-c]
    pads = ()
    extra = []
    if padded:
        pads = tuple(range(2*m, 3*m-2))
        fillers = tuple(range(2*m,3*m+1))
        z = np.r_[z,np.zeros(m+1)]
        extra = list(combinations(fillers, m))
    edges = [(i,j+m)+pads for i in range(m) for j in range(m)
             if (i-j)%m == 0 or (i+j)%m == 0] + [tuple(range(m))] + extra
    links = [(0,m+j)+pads for j in range(1,r+1)]
    return z,edges,links


def moment_order(A, x, y, tol=1e-10):
    for k in range(1,int(A.sum(1).max())+1):
        if np.max(np.abs(A @ (x**k-y**k)))>tol:
            return k
    return None


def audit_family(r,pad):
    z,e,links=family(r,pad)
    m=2*r+1
    n=len(z)
    A=incidence(n,e)
    assert separating(A) and n-rank(A)==r
    if pad:
        assert set(A.sum(1))=={m}
    assert int(z.argmax())==0 and int(z.argmin())==m
    # In the cyclic group, the zero coefficient of (t+t^-1)^k at roots of unity.
    # Integer arithmetic verifies exact cancellation through m-2.
    sums = {}
    for k in range(1,m+1,2):
        numerator=2*m*sum(comb(k,j) for j in range(k+1) if (k-2*j)%m==0)
        diff=Fraction(numerator,2**k)
        assert diff == (Fraction(m,2**(m-2)) if k==m else 0)
        sums[str(k)]=str(diff)
    d=moment_order(A,z,-z)
    assert d==m
    assert moment_order(incidence(n,e+links[:1]),z,-z)==1
    assert rank(incidence(n,e+links))==n
    return dict(r=r,m=m,padded=pad,arms=n,actions=len(e),rank=n-r,d=d,
                exponent=2*d,odd_differences=sums,one_link_d_binary=1,
                all_links_rank=n,gap=float(z.max()-np.sort(z)[-2]))


def exhaustive():
    """All allowed batches of size >=2 for n=4. Exact integer differences."""
    n=4
    edges=[e for b in range(2,n+1) for e in combinations(range(n),b)]
    A=incidence(n,edges)
    X=np.array([v for v in product((-1,0,1),repeat=n) if v.count(max(v))==1])
    ix,jx=zip(*[(i,j) for i,j in combinations(range(len(X)),2)
                if X[i].argmax()!=X[j].argmax()])
    diffs=[np.abs((X[list(ix)]**k-X[list(jx)]**k)@A.T)>0 for k in range(1,n+1)]
    counts=Counter()
    for mask in range(1,1<<len(edges)):
        idx=[i for i in range(len(edges)) if (mask>>i)&1]
        M=A[idx]
        if not separating(M):
            continue
        r=n-rank(M)
        b=int(M.sum(1).max())
        hit=np.zeros(len(ix),bool)
        for k,sep in enumerate(diffs,1):
            hit |= sep[:,idx].any(1)
            if hit.all():
                break
        assert hit.all() and k<=min(b,2*r+1)
        counts[f'r={r},d={k}']+=1
    return dict(arms=n,menus_tested=(1<<len(edges))-1,separating=sum(counts.values()),
                profiles=len(X),cross_winner_pairs=len(ix),counts=dict(counts))


def classify_bank(X,edges):
    """Return all cross-winner pairs and their first separating orders, integer bank."""
    X=np.asarray(X,dtype=object)
    if any(sum(row==max(row))!=1 for row in X):
        raise ValueError('a unique winner is required')
    A=incidence(X.shape[1],edges)
    return {(i,j):moment_order(A,X[i],X[j],tol=0)
            for i,j in combinations(range(len(X)),2) if X[i].argmax()!=X[j].argmax()}


def repair(X,edges,options,k=1):
    """Brute force minimum-cardinality augmentation for a small integer bank."""
    for size in range(len(options)+1):
        for add in combinations(options,size):
            deg=classify_bank(X,list(edges)+list(add))
            if all(d is not None and d<=k for d in deg.values()):
                return add
    return None


def bound(d,eta=.05):
    """Analytic KL upper bound and constructive error for m=3, d=signal/noise."""
    if not 0<eta<.5 or d<=0:
        raise ValueError('requires 0 < eta < .5 and d > 0')
    x=.75*d*d
    L=(16/3)*sinh(x)*sinh(x/2)**2
    cap=.5*exp(x)*L
    target=(1-2*eta)*log((1-eta)/eta)
    n=ceil(3*(NormalDist().inv_cdf(1-eta)/(1.5*d))**2)
    return dict(delta=d,eta=eta,L2_squared=L,KL_cap=cap,
                expected_lower=target/cap,fixed_lower=ceil(target/cap),
                fixed_repaired=n,repair_error=NormalDist().cdf(-1.5*d*sqrt(n/3)))


def panorama_kl(delta,degree):
    """Conditional on location 0 of the high arm. Tensor Gauss-Hermite in 2D."""
    x,w=roots_hermitenorm(degree)
    a,b=np.meshgrid(x,x)
    basis=np.array([[1,-1,0],[1,1,-2]])/np.sqrt([[2.],[6.]])
    u=delta*np.array([1.,-.5,-.5])+np.stack((a,b),-1)@basis
    h=1.5*delta*u
    lr=logsumexp(h,axis=-1)-logsumexp(-h,axis=-1)
    return float((w@lr@w)/(2*np.pi))


def scale(m):
    """Enumerate permutation inner products in high precision, m <= 7."""
    if m not in (3,5,7):
        raise ValueError('small odd m only')
    with mp.workdps(90):
        z=[mp.cos(2*mp.pi*i/m) for i in range(m)]
        v=[mp.fdot(z,p) for p in permutations(z)]
        ds=[mp.mpf(1)/2**j for j in range(2,7)]
        vals=[4*mp.fsum(mp.sinh(t*t*x) for x in v)/len(v) for t in ds]
        slopes=[mp.log(a/b,2) for a,b in zip(vals,vals[1:])]
        assert abs(slopes[-1]-2*m)<mp.mpf('.0001')
        return dict(m=m,delta=list(map(float,ds)),squared_L2=list(map(float,vals)),
                    log2_ratios=list(map(float,slopes)))


def run():
    rows=[]
    for d in [.25,.5,.75,1.]:
        r=bound(d)
        r['KL_gh48']=panorama_kl(d,48)
        r['KL_gh96']=panorama_kl(d,96)
        assert 0<r['KL_gh96']<r['KL_cap']
        rows.append(r)
    X=[[1,0,0],[0,1,-1]]
    assert classify_bank(X,[(0,1),(1,2)])=={(0,1):2}
    assert repair(X,[(0,1),(1,2)],[(0,2)])==((0,2),)
    return dict(family=[audit_family(r,pad) for r in range(1,6) for pad in [False,True]],
                exhaustive=exhaustive(),finite=rows,scales=[scale(m) for m in (3,5,7)])


if __name__=='__main__':
    import json
    print(json.dumps(run(),indent=2))
