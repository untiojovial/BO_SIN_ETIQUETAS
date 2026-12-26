"""Twenty-four metadata bits across rounds, m=4. Alternative finite checks."""
from itertools import permutations,combinations
from fractions import Fraction
from collections import defaultdict
import math
import mpmath as mp
import numpy as np


def encoder(pair):
    """16 messages. Eight disjoint pairs, eight singletons. Independent of scores."""
    perm=list(permutations(range(4)))
    i,j=pair
    swap=list(range(4))
    swap[i],swap[j]=swap[j],swap[i]
    classes={}
    code=[]
    for p in perm:
        q=tuple(swap[a] for a in p)
        slots=tuple(sorted((p.index(i),p.index(j))))
        label=min(p,q) if slots in ((0,1),(0,2),(0,3),(1,2)) else p
        code.append(classes.setdefault(label,len(classes)))
    return np.array(code)


def gram_exact():
    """Compute sum of conditional information matrices directly with rational numbers."""
    permutations4=list(permutations(range(4)))
    G=[[Fraction(0) for _ in range(4)] for _ in range(4)]
    for pair in combinations(range(4),2):
        groups=defaultdict(list)
        for p,c in zip(permutations4,encoder(pair)):
            groups[int(c)].append(p)
        assert sorted(map(len,groups.values()))==[1]*8+[2]*8
        for group in groups.values():
            k=len(group)
            D=[[Fraction(sum(p[q]==i for p in group),k)-Fraction(1,4)
                for i in range(4)] for q in range(4)]
            for i,j in [(i,j) for i in range(4) for j in range(4)]:
                G[i][j]+=Fraction(k,144)*sum(row[i]*row[j] for row in D)
    for i in range(4):
        for j in range(4):
            assert G[i][j]==Fraction(7,9)*(int(i==j)-Fraction(1,4))
    return [[str(x) for x in row] for row in G]


def alternate_bounds():
    """Independent high-precision computations for the two-profile illustration."""
    with mp.workdps(70):
        # The determinant is a Vandermonde product, since the four means are equispaced.
        z=[mp.exp(mp.mpf(i)/18) for i in (-3,-1,1,3)]
        det=mp.fprod(b-a for a,b in combinations(z,2))
        n=mp.mpf('.9')*mp.log(19)*12/(mp.exp(mp.mpf(5)/18)*det)
        assert 1055838<n<1055839
        # The positive-bit half has generating polynomial 1+2x+4x²+x³+3x⁴+x⁵.
        # Extract its nth power by direct polynomial multiplication in integers.
        p=[1]
        errors={}
        for count in range(1,22):
            p=np.convolve(np.asarray(p,dtype=object),np.asarray([1,2,4,1,3,1],dtype=object)).tolist()
            if count in (20,21):
                e=mp.fsum(w*mp.erfc(4*i/(6*mp.sqrt(40*count))) for i,w in enumerate(p))/(2*12**count)
                errors[count]=float(e)
        assert errors[21]<.05<errors[20]
        return dict(parity=mp.nstr(n,30),error20=errors[20],error21=errors[21])


def opt_trace(m,L):
    """Sharp intervals of the trace bound. The remaining middle gap is open."""
    N=math.factorial(m)
    if not 3<=m or not 1<=L<=N:
        raise ValueError('m>=3, 1<=L<=m!')
    if L<=m:
        return Fraction(L-1,m-1)
    if L<N//6:
        return None
    if L<=N//2:
        return m-1-Fraction(5,2)+Fraction(3*L,N)
    return m-3+Fraction(2*L,N)


def partition(m,L):
    """Optimal trace on proved intervals. A public random relabeling isotropizes it."""
    N=math.factorial(m)
    if opt_trace(m,L) is None:
        raise ValueError('No sharp construction specified for the open interval')
    groups=defaultdict(list)
    for p in permutations(range(m)):
        if L<=m:
            groups[p.index(0)*L//m].append(p)
        else:
            groups[p[:-3]].append(p)
    if L<=m:
        return list(groups.values())
    # In each cell, pair permutations differing by a swap of the last two slots.
    cells=[]
    extra=min(L,N//2)-N//6
    for g in groups.values():
        level=min(2,extra)
        extra-=level
        if level==0:
            cells.append(g)
        elif level==1:
            cells.extend((g[:2],g[2:]))
        else:
            cells.extend((g[:2],g[2:4],g[4:]))
    for i in range(max(0,L-N//2)):
        u,v=cells[i]
        cells[i]=[u]
        cells.append([v])
    return cells


def trace_certificate(m,L):
    cells=partition(m,L)
    assert len(cells)==L
    assert len(set(p for g in cells for p in g))==sum(map(len,cells))==math.factorial(m)
    # A matrix of counts gives sum |cell| * ||E[P|cell]-J/m||_F^2.
    total=Fraction(0)
    for g in cells:
        counts=[[0]*m for j in range(m)]
        for p in g:
            for j,label in enumerate(p):
                counts[j][label]+=1
        total+=Fraction(sum(k*k for row in counts for k in row),len(g))-len(g)
    tr=total/math.factorial(m)
    assert tr==opt_trace(m,L)
    return str(tr)


def run():
    # Exact per-action optima for m=4, in eighteenths of normalized information.
    values=[int(18*opt_trace(4,min(2**b,24))/3) for b in range(6)]
    assert values==[0,2,6,9,14,18]
    best=[0]
    for b in range(1,25):
        best.append(max(best[b-j]+values[j] for j in range(1,min(5,b)+1)))
    assert best[24]==86
    curves={str(m):{str(L):trace_certificate(m,L) for L in range(1,math.factorial(m)+1)
                    if opt_trace(m,L) is not None} for m in (3,4,5)}
    return dict(unit='eighteenths',min_eigenvalues_scaled=values,budget_bound=best,
                optimal_traces=curves,four_bit_matrix=gram_exact(),checks=alternate_bounds())


if __name__=='__main__':
    import json
    print(json.dumps(run(),indent=2))
