"""Regression tests. Run with python -B src/checks.py."""
import unittest
from itertools import permutations
import numpy as np
from scipy.special import logsumexp
from design import (audit_family,incidence,rank,separating,classify_bank,repair,bound,
                    family,panorama_kl,scale)
from gaussian import (prior,update,start,posterior,verify_components,choose,
                      prep,branches,PAIRS,NOISE)
from replay import menu


class DesignChecks(unittest.TestCase):
    def test_exact_families(self):
        for r in range(1,6):
            for pad in (False,True):
                audit_family(r,pad)

    def test_no_mixed_pair_signal(self):
        for r in (1,2,3):
            z,edges,_=family(r,True)
            diffs=[np.max(np.abs(np.sort(z[list(e)])-np.sort(-z[list(e)]))) for e in edges]
            self.assertEqual(sum(d>1e-10 for d in diffs),1)

    def test_binary_bound(self):
        a=bound(.5)
        self.assertEqual((a['fixed_lower'],a['fixed_repaired']),(496,15))
        self.assertLess(a['repair_error'],.05)
        for t in (.25,.5,.75,1.):
            self.assertAlmostEqual(panorama_kl(t,48),panorama_kl(t,96),8)
            self.assertLess(panorama_kl(t,96),bound(t)['KL_cap'])

    def test_norm(self):
        row=scale(3)
        for d,f in zip(row['delta'],row['squared_L2']):
            self.assertAlmostEqual(f/bound(d)['L2_squared'],1,12)

    def test_lost_identity(self):
        X=[[3,1,0],[1,3,0]]
        E=[(0,1),(0,1,2)]
        self.assertIsNone(classify_bank(X,E)[0,1])
        self.assertFalse(separating(incidence(3,E)))
        self.assertIsNone(repair(X,E,[]))

    def test_decision_not_recovery(self):
        X=[[4,1,0],[4,0,1],[0,4,1]]
        # First two profiles are indistinguishable and have the same maximizer.
        self.assertEqual(classify_bank(X,[(0,1,2),(1,2)]),{(0,2):1,(1,2):1})

    def test_pair_path(self):
        X=[[1,0,0],[0,1,-1]]
        E=[(0,1),(1,2)]
        self.assertEqual(classify_bank(X,E)[0,1],2)
        self.assertEqual(repair(X,E,[(0,2)]),((0,2),))

    def test_archive_menu(self):
        A=incidence(8,menu((0,1,2)))
        self.assertEqual(rank(A),4)
        for i in range(6):
            self.assertTrue(separating(np.delete(A,i,axis=0)))


class GaussianChecks(unittest.TestCase):
    def test_all_orientations(self):
        self.assertLess(verify_components(),1e-11)

    def test_symmetry(self):
        p=PAIRS[:3]
        a=b=start(prior(),3)
        for i in range(3):
            y=np.random.default_rng(i).normal(size=(3,2))
            a=update(a,p,y)
            b=update(b,p,y[:,::-1])
            for s,t in zip(a,b):
                np.testing.assert_array_equal(s,t)
            self.assertTrue(np.all(np.linalg.eigvalsh(a[2])>0))
            np.testing.assert_allclose(np.exp(a[1]).sum(1),1)
            self.assertEqual(a[0].shape[1],2**(i+1))

    def test_sum_direct(self):
        K=prior()
        p=PAIRS[[4]]
        h=np.eye(6)[p[0]].sum(0)
        y=np.array([[-.4,1.8]])
        new=update(start(K,1),p,y,'sum')
        expected=K@h*y.sum()/(h@K@h+2*NOISE**2)
        np.testing.assert_allclose(posterior(new)[0],expected,atol=1e-12)

    def test_labels(self):
        s=start(prior(),1)
        p=PAIRS[[1]]
        y=np.array([[-1.,2.]])
        a=posterior(update(s,p,y,'labels'))
        b=posterior(update(s,p,y[:,::-1],'labels'))
        self.assertGreater(np.linalg.norm(a-b),1)

    def test_lookahead(self):
        rng=np.random.default_rng(16)
        p=PAIRS[[0,4]]
        state=update(start(prior(),2),p,rng.normal(size=(2,2)))
        for kind in ('labels','bag','sum'):
            x=rng.normal(size=(2,9,2))
            y=x.sum(2,keepdims=True)/np.sqrt(2) if kind=='sum' else x
            op=prep(state,p,kind,NOISE)
            means=branches(state,op,y,kind,True)
            for i in range(9):
                expected=posterior(update(state,p,x[:,i],kind))
                np.testing.assert_allclose(means[:,i],expected,atol=2e-13)

    def test_first_step(self):
        rng=np.random.default_rng(26)
        u=rng.random((16,41))
        z=rng.normal(size=(16,41,2))
        a,x=choose(start(prior(),16),'bag',u,z)
        b,y=choose(start(prior(),16),'sum',u,z)
        np.testing.assert_allclose(x,y,atol=2e-14)
        np.testing.assert_array_equal(a,b)

    def test_choose(self):
        rng=np.random.default_rng(15)
        u=rng.random((8,12))
        z=rng.normal(size=(8,12,2))
        for kind in ('sum','bag','labels'):
            best,s=choose(start(prior(),8),kind,u,z)
            self.assertTrue(np.isfinite(s).all() and (s>=0).all())
            np.testing.assert_array_equal(best,s.argmax(1))




class MessageChecks(unittest.TestCase):
    def test_exact_bounds(self):
        from metadata import finite_m4,certify_order,order_exact_error
        from fractions import Fraction
        self.assertEqual(finite_m4()['necessary_ceiling'],1055839)
        for n in (20,21):
            d=certify_order(n)
            self.assertLess(float(Fraction(d['strict_lower'])),order_exact_error(n))
            self.assertLess(order_exact_error(n),float(Fraction(d['strict_upper'])))

    def test_determinants(self):
        from metadata import degrees,parity_calc
        for m in (3,4,5,6):
            self.assertEqual(degrees(m)['parity_degree'],m*(m-1)//2)
            self.assertEqual(parity_calc(m)['parity_fixed_lower'],
                             parity_calc(m,precision=125)['parity_fixed_lower'])

    def test_pointer_and_bounds(self):
        from metadata import matrices,pointer,information
        for m in range(2,8):
            P,pos=matrices(m)
            self.assertEqual(len(pointer(m)['channels']),m-1)
            rng=np.random.default_rng(m)
            for L in (2,m):
                code=rng.integers(L,size=len(P))
                G=information(P,code)
                self.assertLessEqual(np.trace(G),(len(np.unique(code))-1)/(m-1)+1e-12)

    def test_directed_bit(self):
        from metadata import tournament
        import math
        for m in (3,4,5,6):
            self.assertEqual(tournament(m)['maximizers'],math.factorial(m))

    def test_brute_likelihood(self):
        from bit_bo import ORDER,BOOK,PROFILES,prob_plus
        y=np.array([[.4,-.92,.1,1.1]])
        p=prob_plus(y,.5,BOOK)[0]
        for j,h in enumerate(PROFILES):
            v=np.exp(-.5*((y-.5*h[ORDER])**2).sum(1))
            np.testing.assert_allclose(p[:,j],BOOK@(v/v.sum()),atol=1e-14)
        np.testing.assert_allclose(BOOK.mean(1),.5)

    def test_kg_nonnegative(self):
        from bit_bo import BOOK,score,prob_plus
        rng=np.random.default_rng(128)
        w=rng.dirichlet(np.ones(24),size=10)
        p=prob_plus(rng.normal(size=(20,4)),.5,BOOK)
        values=score(w,p)
        self.assertTrue((values>=-1e-14).all())
        np.testing.assert_allclose(values,score(w,1-p),atol=1e-14)




class AllocationChecks(unittest.TestCase):
    def test_exact_traces(self):
        from budget import trace_certificate,opt_trace
        from fractions import Fraction
        for L in range(1,25):
            self.assertEqual(Fraction(trace_certificate(4,L)),opt_trace(4,L))
        self.assertIsNone(opt_trace(5,6))
        for L in (1,5,120,121,255,360,540,720):
            trace_certificate(6,L)

    def test_known_budget(self):
        from budget import run
        cert=run()
        self.assertEqual(cert['min_eigenvalues_scaled'],[0,2,6,9,14,18])
        self.assertEqual(cert['budget_bound'][-1],86)

    def test_other_derivation(self):
        from metadata import order_exact_error
        from budget import alternate_bounds
        r=alternate_bounds()
        for n in (20,21):
            self.assertAlmostEqual(r['error'+str(n)],order_exact_error(n),13)

    def test_16_symbol_likelihood(self):
        from budget import encoder
        from bit_bo import slot_weights,ORDER,PAIRS,MAP,PROFILES
        y=np.array([[.4,.85,-.9,.7]])
        for pair in PAIRS:
            code=encoder(pair)
            for s in range(16):
                p=slot_weights(y,.5)[0]@(code[MAP]==s)
                brute=[]
                for h in PROFILES:
                    v=np.exp(-.5*((y-.5*h[ORDER])**2).sum(1))
                    brute.append(v[code==s].sum()/v.sum())
                np.testing.assert_allclose(p,brute,atol=2e-14)


if __name__=='__main__':
    unittest.main(verbosity=2)
