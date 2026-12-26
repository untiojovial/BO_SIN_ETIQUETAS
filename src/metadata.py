"""Small-scale certificates for the channel-design extension.

P[row, arm] maps named means to arbitrary slots. A message may depend on P
and a known schedule, never on a measured value or the hidden profile.
"""
import math
from fractions import Fraction
from itertools import permutations, product
import numpy as np
import mpmath as mp
from scipy.special import ndtr
from collections import Counter


def matrices(m):
    if not 2<=m<=7:
        raise ValueError('enumerator intended for 2 to 7 arms')
    orders=np.array(list(permutations(range(m))))
    return np.eye(m)[orders],orders.argsort(axis=1)


def information(P,code):
    m=P.shape[1]
    G=np.zeros((m,m))
    for label in np.unique(code):
        mask=code==label
        D=P[mask].mean(0)-1/m
        G+=mask.mean()*D.T@D
    return G


def pointer(m):
    P,pos=matrices(m)
    Pi=np.eye(m)-1/m
    results=[]
    for L in range(2,m+1):
        mats=[information(P,(pos[:,i]*L)//m) for i in range(m)]
        avg=sum(mats)/m
        target=(L-1)/(m-1)**2
        np.testing.assert_allclose(avg,target*Pi,rtol=0,atol=2e-14)
        results.append(dict(L=L,min_eigen_on_contrasts=float(np.linalg.eigvalsh(avg)[1]),
                            target=target,max_error=float(np.max(np.abs(avg-target*Pi)))))
    return dict(m=m,channels=results)


def tournament(m):
    """Enumerate vertices of the cube over unordered slot pairs (m<=6).
    For a directed query the convex quadratic maximizes at a vertex.
    """
    pairs=[(i,j) for i in range(m) for j in range(i+1,m)]
    B=np.eye(m)[[i for i,j in pairs]]-np.eye(m)[[j for i,j in pairs]]
    orientations=np.array(list(product([-1,1],repeat=len(pairs))))
    norm=np.sum((orientations@B)**2,axis=1)
    maximum=int(max(norm))
    assert maximum==m*(m*m-1)//3
    assert (norm==maximum).sum()==math.factorial(m)
    return dict(m=m,vertices=len(norm),max_norm_sq=maximum,maximizers=int((norm==maximum).sum()))


def bit_classes(m):
    """Conditional output laws under parity and relative order, two known profiles."""
    P,pos=matrices(m)
    parity=np.ones(len(P),dtype=int)
    for i in range(m):
        for j in range(i+1,m):
            parity*=np.where(pos[:,i]>pos[:,j],-1,1)
    before=np.where(pos[:,0]<pos[:,-1],1,-1)
    t=np.arange(m-1,-m,-2)
    assert parity.sum()==before.sum()==0
    return P,pos,parity,before,t


def degrees(m):
    """Exact integer tensor norm differences for the two messages."""
    P,pos,parity,before,t=bit_classes(m)
    # central symmetry under swapping first and last named arms
    V=(P@t).astype(int)
    K=m*(m-1)//2
    # Compute ||mean_even M_k-mean_odd M_k||^2 via parity convolution.
    cnt=Counter()
    for a,s in zip(V@t,parity):
        cnt[int(a)]+=int(s)
    vals=[Fraction(4*sum(s*a**k for a,s in cnt.items()),math.factorial(m))
          for k in range(K+1)]
    assert all(v==0 for v in vals[:-1]) and vals[K]>0
    G=information(P,parity)
    np.testing.assert_allclose(G,0,atol=1e-14)
    energy=np.sum((2*np.mean(before[:,None]*V,axis=0)/(m-1))**2)
    exact=Fraction(16*(m+1),3*m*(m-1))
    assert abs(energy-float(exact))<1e-12
    return dict(m=m,parity_degree=K,exponent=2*K,first_nonzero_unscaled=str(vals[K]),
                order_energy=str(exact),parity_lower_orders_zero=True)


def parity_calc(m,delta='.5',precision=90):
    """Haar inner product from determinant and a second evaluation via permutations."""
    with mp.workdps(precision):
        d=mp.mpf(delta)
        P,pos,parity,before,t=bit_classes(m)
        v=[mp.mpf(int(i))/(m-1) for i in t]
        L=4*mp.det(mp.matrix([[mp.exp(d*d*a*b) for a in v] for b in v]))/math.factorial(m)
        ints=(P@t@t).astype(int)
        direct=4*mp.fsum(int(s)*mp.exp(d*d*int(a)/(m-1)**2)
                         for s,a in zip(parity,ints))/math.factorial(m)
        assert mp.almosteq(L,direct,rel_eps=mp.mpf('1e-28'),abs_eps=mp.mpf('1e-50'))
        cap=mp.exp(d*d*mp.fdot(v,v)/2)*L/2
        necessary=mp.mpf('.9')*mp.log(19)/cap
        mu=d*2*(m+1)/3
        V=int(t@t)*(1+d*d*mp.fdot(v,v))
        n=int(mp.ceil(2*V*mp.log(20)/mu**2))
        means=before*ints
        assert Fraction(int(means.sum()),len(means)*(m-1))==Fraction(2*(m+1),3)
        return dict(m=m,delta=float(d),L2_squared=float(L),KL_cap=float(cap),
                    parity_lower_raw=mp.nstr(necessary,30),parity_fixed_lower=str(int(mp.ceil(necessary))),
                    order_mean=float(mu),proxy_variance=float(V),order_fixed_sufficient=n,
                    error_cap=float(mp.exp(-n*mu**2/(2*V))))


def finite_m4():
    """Independent finite certificate with rational tail bounds, no floating-point logs.

    exp(x) is bracketed by a Taylor sum and geometric tail for 0<=x<=1.
    log(19) lies between the corresponding series bounds for 2*atanh(9/10).
    """
    def eb(x,J=32):
        x=Fraction(x)
        if x<0:
            lo,hi=eb(-x,J)
            return 1/hi,1/lo
        assert x<=1
        z=sum(x**k/math.factorial(k) for k in range(J+1))
        tail=(x**(J+1)/math.factorial(J+1))/(1-x/(J+2))
        return z,z+tail
    t=[3,1,-1,-3]
    lo=hi=Fraction(0)
    for p in permutations(range(4)):
        s=(-1)**sum(p[i]>p[j] for i in range(4) for j in range(i+1,4))
        a,b=eb(Fraction(sum(t[i]*t[j] for i,j in enumerate(p)),36))
        lo+=a if s==1 else -b
        hi+=b if s==1 else -a
    el,eh=eb(Fraction(5,18))
    kl_lo=el*lo/12
    kl_hi=eh*hi/12
    q=Fraction(9,10)
    lg=2*sum(q**(2*k+1)/(2*k+1) for k in range(210))
    rest=2*q**421/(421*(1-q*q))
    lower=q*lg/kl_hi
    upper=q*(lg+rest)/kl_lo
    assert 1055838<lower<=upper<1055839
    # At n=68 the sub-Gaussian exponent equals 85/28.
    assert eb(Fraction(85,112))[0]**4>20
    return dict(taylor_degree=32,atanh_terms=210,necessary_floor=1055838,
                necessary_ceiling=1055839,order_sufficient=68,upper_error_lt_one_over_20=True)


def order_exact_error(n=68):
    """Conditional normal convolution over all possible per-round projected means."""
    P,pos,parity,before,t=bit_classes(4)
    freq=Counter(map(int,before*(P@t@t)))
    masses={0:1}
    for _ in range(n):
        tmp=Counter()
        for u,w in masses.items():
            for a,c in freq.items():
                tmp[u+a]+=w*c
        masses=tmp
    prob=sum(float(Fraction(w,24**n))*ndtr(-a/(6*math.sqrt(20*n))) for a,w in masses.items())
    return float(prob)


def run():
    return dict(pointer=[pointer(m) for m in range(2,8)],
                tournament=[tournament(m) for m in range(3,7)],
                degrees=[degrees(m) for m in range(3,7)],
                finite=[parity_calc(m) for m in range(3,7)],
                rational_m4=finite_m4(),order_bands=[certify_order(n) for n in (20,21)],
                rule_error={str(n):order_exact_error(n) for n in (15,20,21,22,23,24,25,30,68)})


def certify_order(n):
    """Integrate the normal CDF by rational Taylor bounds after exact convolution."""
    t=(3,1,-1,-3)
    freq=Counter((1 if p.index(0)<p.index(3) else -1)*sum(t[i]*t[j] for i,j in enumerate(p))
                 for p in permutations(range(4)))
    poly={0:1}
    for _ in range(n):
        tmp=Counter()
        for u,w in poly.items():
            for a,c in freq.items():
                tmp[u+a]+=w*c
        poly=tmp
    assert sum(poly.values())==24**n
    # Error = 1/2 - R/(6 sqrt(40*pi*n)). Bound the integral of exp(-z^2/2).
    J=40
    def term(k,absolute=False):
        moment=sum((abs(a) if absolute else a)**(2*k+1)*w for a,w in poly.items())
        return Fraction(moment,(1440*n)**k*math.factorial(k)*(2*k+1)*24**n)
    R=sum((-1)**k*term(k) for k in range(J+1))
    eps=term(J+1,True)
    p_lo,p_hi=Fraction(223,71),Fraction(22,7)
    assert R>eps
    band={20:(51,52),21:(47,48)}[n]
    low,high=map(lambda k:Fraction(k,1000),band)
    assert (R+eps)**2 < (Fraction(1,2)-low)**2*1440*n*p_lo
    assert (R-eps)**2 > (Fraction(1,2)-high)**2*1440*n*p_hi
    return dict(n=n,strict_lower=str(low),strict_upper=str(high),taylor_degree=J)


if __name__=='__main__':
    import json
    print(json.dumps(run(),indent=2))


