"""Standalone verification cases. This file does not dispatch external jobs."""
from collections import Counter
from itertools import product, combinations_with_replacement
from math import gcd, lcm
import json
from pathlib import Path
import random
import sys
from parity import analyze, weight
from examples import single_end, pin_ring, exact_spectrum

def enumerate_perfect(n, edges):
    # Independent exact-cover recursion, fewest choices first. Indexed by row.
    adj=[[] for _ in range(n)]
    for i,j,c in edges:
        adj[i].append((j,c))
    order=sorted(range(n),key=lambda i:len(adj[i]))
    cur=[None]*n
    def visit(depth,used):
        if depth==n:
            yield tuple(cur)
            return
        i=order[depth]
        for j,c in adj[i]:
            if not (1<<j)&used:
                cur[i]=(j,c)
                yield from visit(depth+1,used|(1<<j))
    yield from visit(0,0)

def max_gain(a,b):
    # Undirected union of the two matchings on rows and columns, collapsed
    # by transitive component merging. Does not use parity.cycles.
    n=len(a)
    lab=list(range(2*n))
    for assignment in (a,b):
        for i,(j,_) in enumerate(assignment):
            l,r=lab[i],lab[j+n]
            if l!=r:
                lab=[l if k==r else k for k in lab]
    scores=Counter()
    for i in range(n):
        scores[lab[i]]+=b[i][1]-a[i][1]
    return max((abs(x) for x in scores.values()),default=0)

def compare(n,edges,check_promise):
    report=analyze(n,edges)
    ans=set()
    support=set(edges)
    largest=0
    for m in enumerate_perfect(n,edges):
        ans.add(weight(m))
        if check_promise:
            largest=max(largest,max_gain(report.anchors[0],m))
    if not ans:
        assert not report.anchors and not report.upper and not report.witnesses
        return Counter(boards=1,infeasible=1)
    a=min(ans)
    b=max(ans)
    g=gcd(*(t-a for t in ans))
    assert report.step==g
    assert weight(report.anchors[0])==a
    if g:
        assert weight(report.anchors[1])==b
    expected=set()
    for parity in (0,1):
        values=[t for t in ans if ((t-a)//(g or 1))%2==parity]
        if values:
            expected.update(range(min(values),max(values)+1,2*(g or 1)))
    assert expected==report.upper and ans<=report.upper
    for t,m in report.witnesses.items():
        assert len(m)==n==len({j for j,_ in m})
        assert all((i,j,c) in support for i,(j,c) in enumerate(m))
        assert weight(m)==t and t in ans
    for k in range(-1,n+2):
        verdict,_=report.decide(k)
        assert verdict=='unknown' or (verdict=='yes')==(k in ans)
    result=Counter(boards=1,feasible=1,complete=int(not report.unknown),
                   unknown_yes=len(report.unknown&ans),unknown_no=len(report.unknown-ans),
                   witnesses=len(report.witnesses))
    if check_promise and largest<=2*g:
        result['promise']=1
        assert not report.unknown
    return result

def boards(spec):
    n=spec['n']
    if spec['kind']=='random':
        gen=random.Random(spec['seed'])
        for _ in range(spec['count']):
            p=gen.sample(range(n),n)
            density=gen.choice([0.14,0.23,0.38,0.50])
            yield [(i,j,c) for i in range(n) for j in range(n)
                   for c in ([0,1] if gen.random()<0.06 else [gen.randrange(2)])
                   if p[i]==j or gen.random()<density]
        return
    if spec['kind']=='all':
        for i in range(spec['index'],4**(n*n),spec['parts']):
            yield [(u,v,c) for u in range(n) for v in range(n)
                   for c in (0,1) if i & (1<<(2*(u*n+v)+c))]
        return
    # At least one doubly lexicographic representative per row/column orbit.
    # Not a complete enumeration of labelled boards.
    palette=(0,1,2) if spec['kind']=='partial' else (1,2)
    rows=list(product(palette,repeat=n))
    for i in range(spec['index'],len(rows),spec['parts']):
        for other in combinations_with_replacement(rows[i:],n-1):
            a=(rows[i],)+other
            cols=list(zip(*a))
            if cols!=sorted(cols):
                continue
            yield [(i,j,c-1) for i,row in enumerate(a) for j,c in enumerate(row) if c]

def run(spec):
    stat=Counter()
    if spec['kind']=='ring':
        k,q=spec['k'],spec['q']
        n,e,stages=pin_ring(k,q)
        ref=k*q-1
        values=Counter()
        # Enumerate route selections and the bijections between stages
        # algebraically, then compare the smallest boards with edge enumeration.
        from math import comb, factorial
        s=(k+1)//2
        values[ref]=1
        for t in range(1,s+2):
            for j in range(k+1):
                number=(comb(k,j)*comb(s,t-1)**j*comb(s,t)**(k-j)*factorial(t)**k)
                if number:
                    values[ref+q*(t*k-2*j)+t]+=number
        assert set(values)==exact_spectrum(k,q)
        assert min(x for x in values if x%q==ref%q)==ref and values[ref]==1
        assert n==k*q-1+s*(k*q+1)
        assert len(e)==len(set(e))
        rep=analyze(n,e)
        assert set(rep.witnesses)<=set(values)<=rep.upper
        if q%2==0:
            assert ref in rep.witnesses
        if k==3 and q==2:
            assert values==Counter(weight(x) for x in enumerate_perfect(n,e))
        return {'n':n,'m':len(e),'spectrum':sorted(values),'required_pins':s,
                'target':ref,'found':ref in rep.witnesses}
    for edges in boards(spec):
        stat.update(compare(spec['n'],edges,spec.get('promise',True)))
    return dict(stat)

if __name__=='__main__':
    spec=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
    result=run(spec)
    (Path(sys.argv[2])/'result.json').write_text(json.dumps({'spec':spec,'stats':result}),encoding='utf-8')
