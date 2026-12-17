"""Regression and local integration tests. Uses NetworkX and the standard library."""
import random
from pathlib import Path
import unittest
from itertools import combinations, product
from parity import analyze
from reserve import solve as lift, petals, tidy, locate, flips
from verify_reserve import matchings
from barrier import instance
from bridge import solve

HERE=Path(__file__).resolve().parent

def expanded(n,board,t):
    return dict(n=2*n,r=t,edges=[(i,n+j,c) for i,j,c in board])

def exact_counts(n,e):
    return {sum(c for _,_,c in m) for m in matchings(n,tidy(e))}

def stress(t):
    n=2+3*t
    e=[(0,1,0),(1,0,1),(0,2,1)]
    for i in range(t):
        j=2+3*i
        e.extend([(j,j+1,0),(j+1,j+2,1),(j+2,j,1),
                  (j+1,j+3 if i+1<t else 1,0)])
    a=[(i,i,0) for i in range(n)]
    b=[p for p in e if p[0]==1 or p[1]==1 and p[0]==0 or
        (p[0]>=2 and (((p[0]-2)%3==1 and p[1]==p[0]+1) or (p[0]-2)%3!=1))]
    def full(board): return tidy(expanded(n,board,0)['edges'])
    return 2*n,full(a+e),full(a),full(b)

class Transfer(unittest.TestCase):
    def test_empty_invalid(self):
        self.assertEqual(solve({'n':0,'edges':[],'r':0})['witness'],[])
        self.assertRaises(ValueError, lift,2,[(0,1,0)],0)
        self.assertRaises(ValueError, solve,dict(n=2,edges=[(2,0,1)],r=1))
        self.assertEqual(solve(dict(n=2,edges=[(0,1,0),(1,0,1),(0,1,1)],r=1))['witness'],[1])
        self.assertEqual(solve(dict(n=3,r=0,edges=[]))['verdict'],'no')

    def test_unknown_is_real(self):
        boards=[
          ([(0,0,1),(0,1,0),(0,2,0),(1,1,1),(1,2,0),(2,1,1),(2,2,1),
            (2,3,0),(3,0,0),(3,1,0),(3,2,1),(3,3,1)],False),
          ([(0,0,1),(0,2,1),(0,3,0),(1,0,0),(1,1,0),(1,3,1),(2,0,0),
            (2,2,1),(3,1,1),(3,2,0)],True)]
        for e,expected in boards:
            self.assertEqual(analyze(4,e).decide(2)[0],'unknown')
            inst=expanded(4,e,2)
            self.assertEqual(2 in exact_counts(8,inst['edges']),expected)
            self.assertEqual(solve(inst,depth=2)['verdict'],'yes' if expected else 'no')

    def test_growth(self):
        n,e,a,b=stress(9)
        p=list(flips(a,b))
        self.assertEqual(locate(n,e,a,p,2)[1],19)
        yes,unk,stats=lift(n,e,2,a,b,depth=None)
        self.assertTrue(stats['initial_interval'])
        self.assertFalse(unk)
        self.assertEqual(set(yes),set(range(20)))

    def test_gap(self):
        for t in (3,5):
            n,e,a,b=petals(t,3)
            got,unk,s=lift(n,e,3,a,b,depth=1)
            self.assertFalse(unk)
            self.assertEqual(set(got),exact_counts(n,e))
            self.assertEqual(s['search_from_min'],1)
            ref=analyze(n//2,[(i,j-n//2,c) for i,j,c in e])
            self.assertTrue(2 in ref.unknown)
            self.assertEqual(len(ref.unknown),t-1)

    def test_markers(self):
        for q in (2,3):
            n,e,marks=instance(3,q)
            self.assertEqual(analyze(n,e).decide(3*q-1)[0],'yes' if q==2 else 'unknown')

    def test_checked_fallback(self):
        n,e,_=instance(3,3)
        inp=expanded(n,e,8)
        self.assertEqual(solve(inp,moduli=())['verdict'],'unknown')
        self.assertRaises(ArithmeticError,solve,inp,moduli=(),fallback=lambda _:dict(verdict='yes',witness=[]))
        idx=[j for j,(u,v,_) in enumerate(e) if u==v]
        ans=solve(inp,moduli=(),fallback=lambda _:dict(verdict='yes',witness=idx))
        self.assertEqual(ans['stats']['path'][-1],'fallback')

    def test_random_general(self):
        rng=random.Random(9137)
        for n in (4,6,8):
            for _ in range(20):
                e=[(i,j,rng.randrange(2)) for i,j in combinations(range(n),2) if rng.random()<0.44]
                true=exact_counts(n,e)
                for k in range(n//2+1):
                    ans=solve(dict(n=n,edges=e,r=k))['verdict']
                    if ans!='unknown':
                        self.assertEqual(ans=='yes', k in true)

    def test_adaptive(self):
        from adaptive import decide
        rng=random.Random(617)
        seen=set()
        for n in (4,6,8):
            for j in range(16):
                e=tidy([(i,k,rng.randrange(2)) for i,k in combinations(range(n),2)
                        if rng.random()<0.48])
                ms=list(matchings(n,e))
                for d in (2,3):
                    for target in range(n//2+1):
                        def oracle(n, edges, d, r):
                            return next((m for m in ms if sum(x[2] for x in m)%d==r),None)
                        got,w,why=decide(n,e,target,d,oracle,cap=None)
                        seen.add(why)
                        self.assertEqual(got,'yes' if any(sum(x[2] for x in m)==target for m in ms) else 'no')
                        if w is not None:
                            self.assertIn(w,ms)
                            self.assertEqual(sum(x[2] for x in w),target)
        self.assertIn('extremes',seen)
        self.assertIn('missing residue',seen)

    def test_old_erratum(self):
        states=[(a,b,t,u,s) for a,b,t in product(range(3),repeat=3)
                for u,s in product(range(2),repeat=2)
                if u+s==t and a+b+t<=2 and (a+2*b+s)%5==4]
        self.assertEqual(states,[(0,2,0,0,0)])

if __name__=='__main__':unittest.main()
