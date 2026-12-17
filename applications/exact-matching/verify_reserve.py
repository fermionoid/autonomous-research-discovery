"""Independent enumeration checks for the one-anchor algorithm on general graphs."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import json, sys, random
from reserve import solve, petals, tidy, flips, cost, active_blocks, incident, locate

def matchings(n,edges):
    # Partition by partner of the smallest free vertex. No optimization calls.
    nbr=[[] for _ in range(n)]
    for u,v,r in edges:
        assert u<v
        nbr[u].append((u,v,r))
    def rec(remaining):
        if not remaining:
            yield frozenset()
            return
        i=min(remaining)
        for e in nbr[i]:
            if e[1] in remaining:
                for tail in rec(remaining-{i,e[1]}):
                    yield tail|{e}
    return rec(set(range(n)))

def check(n,edges,d,depth,seed=0):
    exact=list(matchings(n,edges))
    values={cost(x) for x in exact}
    opts={}
    stats=Counter(graphs=1)
    if len(values)>1:
        low=min(values)
        high=max(values)
        # Vary choices among tied extrema.
        amins=[m for m in exact if cost(m)==low]
        a=amins[seed%len(amins)]
        bmax=[m for m in exact if cost(m)==high]
        b=bmax[seed%len(bmax)]
        opts=dict(minimum=a,maximum=b)
        p=[(g,C) for g,C in flips(a,b) if g]
        core,R,K,_=locate(n,edges,a,p,d)
        oracle={r:min(t for t in values if (t-low)%d==r)
                for r in {(x-low)%d for x in values}}
        for t in oracle.values():
            assert t-low<=(d-1)*R
            assert any(cost(m)==t and m<=core for m in exact)
        for m in exact:
            for g,C in flips(a,m):
                if g%d:
                    hit=[v for v,block in p if incident(block)&incident(C)]
                    assert C<=core and 0<g<=sum(hit)<=R and hit.count(d)<=K
                    stats['charged']+=1
    got,unknown,report=solve(n,edges,d,depth=depth,**opts)
    assert not unknown & got.keys()
    assert got.keys()<=values<=unknown|got.keys()
    assert all(x in exact and cost(x)==k for k,x in got.items())
    if depth is None:
        assert not unknown
    if unknown:
        stats['partial']+=1
    if report.get('certificate'):
        stats['certified_parameters']+=1
        if depth is None or depth>=max(report['low_bound'],report['tail']-1):
            assert not unknown
        if not unknown:
            assert report['search_from_max']<max(1,report['tail']) or depth is not None
    stats['assignments']=len(exact)
    stats['witnesses']=len(got)
    stats['unresolved_feasible']=len(values&unknown)
    stats['unresolved_infeasible']=len(unknown-values)
    return stats

def items():
    for i in range(8):
        yield dict(kind='exhaustive',i=i)
    for n in (6,8,10):
        for i in range(8):
            yield dict(kind='random',n=n,seed=n*1000+i,count=90)
    for i in range(3):
        yield dict(kind='petals',d=i+3)

def run(s):
    total=Counter()
    if s['kind']=='exhaustive':
        for mask in range(s['i'],4**6,8):
            board=tidy((u,v,c) for i,(u,v) in enumerate(combinations(range(4),2))
                        for c in range(2) if mask & (1<<(2*i+c)))
            for d in (1,2):
                total.update(check(4,board,d,None,mask))
    elif s['kind']=='random':
        n=s['n']
        rng=random.Random(s['seed'])
        for i in range(s['count']):
            prob=rng.choice([0.22,0.35,0.52])
            e={(u,v,rng.randrange(2)) for u,v in combinations(range(n),2)
               if rng.random()<prob}
            perm=rng.sample(range(n),n)
            e.update((perm[j],perm[j+1],rng.randrange(2)) for j in range(0,n,2))
            if i%5==0:
                u,v,c=rng.choice(sorted(e))
                e.add((u,v,1-c))
            board=tidy(e)
            d=rng.randint(1,n//2)
            depth=None if n==6 else i%2
            total.update(check(n,board,d,depth,i))
    else:
        d=s['d']
        for t in (3,4,5,10,16):
            n,e,a,b=petals(t,d)
            got,unknown,report=solve(n,e,d,a,b,depth=1)
            assert report['certificate'] and report['R']==d
            assert set(got)=={d*i+j for i in range(t+1) for j in (0,1) if d*i+j<=d*t}
            assert not unknown
            assert all(m<=e and len(incident(m))==2*len(m)==n and cost(m)==x for x,m in got.items())
            total['graphs']+=1
            total['witnesses']+=len(got)
    return dict(total)

if __name__=='__main__':
    if len(sys.argv)==1:
        print(json.dumps(dict(workers=4,items=list(items())),indent=2))
    else:
        spec=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
        result=run(spec)
        (Path(sys.argv[2])/'result.json').write_text(json.dumps(dict(spec=spec,stats=result)))
