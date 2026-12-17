"""Exact counts on bipartite boards via parity extrema and independent flips.

A board has n rows, n columns, and arcs (row, column, red) with red in {0,1}.
A matching stores (column, red) at each row. Parallel opposite colours are OK.
Unknown is a possible result. No assumptions on input cycle gains are needed.
"""
from dataclasses import dataclass
from itertools import combinations

def weight(m):
    return sum(red for _, red in m)

def validate(n, edges):
    if not isinstance(n, int) or n < 0:
        raise ValueError('expected a nonnegative number of rows')
    board = sorted(set(map(tuple, edges)))
    for i,j,c in board:
        if not all(type(x) is int for x in (i,j,c)) or not (0<=i<n and 0<=j<n and c in (0,1)):
            raise ValueError('expected zero-based row, column, binary colour')
    return board

def optimum(n, edges, sign):
    """Shortest augmenting path assignment. sign=1 minimizes; -1 maximizes."""
    # A missing cell of cost n+1 cannot occur if a genuine assignment exists.
    cost = [[n+1]*(n+1) for _ in range(n+1)]
    for i,j,c in edges:
        cost[i+1][j+1] = min(cost[i+1][j+1], c if sign==1 else 1-c)
    u,v,owner = ([0]*(n+1) for _ in range(3))
    for row in range(1,n+1):
        owner[0] = row
        j = 0
        distance, parent, done = [10*(n+2)**2]*(n+1),[0]*(n+1),[False]*(n+1)
        while owner[j]:
            done[j] = True
            i = owner[j]
            next_col = 0
            for k in range(1,n+1):
                if done[k]:
                    continue
                d = cost[i][k]-u[i]-v[k]
                if d < distance[k]:
                    distance[k],parent[k] = d,j
                if distance[k] < distance[next_col]:
                    next_col = k
            shift = distance[next_col]
            for k in range(n+1):
                if done[k]:
                    u[owner[k]] += shift
                    v[k] -= shift
                else:
                    distance[k] -= shift
            j = next_col
        while j:
            prev = parent[j]
            owner[j] = owner[prev]
            j = prev
    result = [None]*n
    for j in range(1,n+1):
        i = owner[j]
        c = cost[i][j]
        if c > 1:
            return None
        result[i-1] = (j-1,c if sign==1 else 1-c)
    return tuple(result)

def residual(ref,edges,sign):
    """Cost directed so every directed cycle has nonnegative weight."""
    owner = {j:i for i,(j,_) in enumerate(ref)}
    return [(i,owner[j],sign*(c-ref[i][1]),c) for i,j,c in edges if ref[i]!=(j,c)]

def normalize(n, arcs):
    """Root distances within each SCC computed by a single all-pairs pass."""
    from math import gcd, inf
    dist=[[0 if i==j else inf for j in range(n)] for i in range(n)]
    for i,j,d,_ in arcs:
        dist[i][j]=min(dist[i][j],d)
    for k in range(n):
        for i in range(n):
            if dist[i][k]==inf:
                continue
            left=dist[i][k]
            for j in range(n):
                dist[i][j]=min(dist[i][j],left+dist[k][j])
    assert all(dist[i][i]==0 for i in range(n))
    h=[dist[next(j for j in range(n) if dist[i][j]<inf and dist[j][i]<inf)][i]
       for i in range(n)]
    costs=[]
    g=0
    for i,j,d,c in arcs:
        if dist[j][i]==inf:
            continue
        gap=d+h[i]-h[j]
        assert gap>=0
        g=gcd(g,gap)
        costs.append((i,j,gap,c))
    return g, costs

def parity_mate(ref, edges, sign):
    """Optimize over matchings opposite to ref *after* dividing by gcd."""
    from heapq import heappush, heappop
    from math import inf
    n=len(ref)
    g,costs=normalize(n,residual(ref,edges,sign))
    if not g:
        return 0,None
    adj=[[] for _ in range(n)]
    for i,j,d,c in costs:
        adj[i].append((j,d//g,c))
    best=(inf,inf)
    mate=None
    for root in range(n):
        source=2*root
        dist=[(inf,inf)]*(2*n)
        dist[source]=(0,0)
        pred=[None]*(2*n)
        heap=[(0,0,source)]
        while heap:
            d,l,x=heappop(heap)
            if (d,l)>=best:
                break
            if (d,l)!=dist[x]:
                continue
            if x==source+1:
                best=(d,l)
                updates=[]
                while x!=source:
                    y,c=pred[x]
                    updates.append((y//2,ref[x//2][0],c))
                    x=y
                # May fail simplicity for this root. The global optimum is simple.
                mate=updates
                break
            for j,t,c in adj[x//2]:
                y=2*j+((x+t)%2)
                if (d+t,l+1)<dist[y]:
                    pred[y]=(x,c)
                    dist[y]=(d+t,l+1)
                    heappush(heap,(d+t,l+1,y))
    assert mate and len({i for i,_,_ in mate})==len(mate)
    ans=list(ref)
    for i,j,c in mate:
        ans[i]=(j,c)
    assert sign*(weight(ans)-weight(ref))==best[0]*g and best[0]%2
    return g,tuple(ans)

def cycles(a,b):
    """Partition changes from a to b into independent row sets."""
    where={j:i for i,(j,_) in enumerate(a)}
    seen=set()
    for i in range(len(a)):
        if i in seen or a[i]==b[i]:
            continue
        rows=[]
        j=i
        while j not in seen:
            seen.add(j)
            rows.append(j)
            j=where[b[j][0]]
        assert j==i
        yield sum(b[h][1]-a[h][1] for h in rows),rows

def interpolate(a,b):
    # Each reachable sum is inserted once, with one predecessor.
    first=weight(a)
    prev={first:None}
    for d,rows in cycles(a,b):
        for t in list(prev):
            if t+d not in prev:
                prev[t+d]=(t,rows)
    for t in prev:
        out=list(a)
        p=t
        while p!=first:
            p,rows=prev[p]
            for i in rows:
                out[i]=b[i]
        yield t,tuple(out)

@dataclass
class Report:
    anchors: tuple
    step: int
    upper: set
    witnesses: dict

    @property
    def unknown(self):
        return self.upper - self.witnesses.keys()

    def decide(self,k):
        if k in self.witnesses:
            return 'yes',self.witnesses[k]
        return ('unknown' if k in self.upper else 'no'),None

def analyze(n,edges):
    e=validate(n,edges)
    lo=optimum(n,e,1)
    if lo is None:
        return Report((),0,set(),{})
    g,lo_other=parity_mate(lo,e,1)
    a=weight(lo)
    if not g:
        return Report((lo,),0,{a},{a:lo})
    hi=optimum(n,e,-1)
    h,hi_other=parity_mate(hi,e,-1)
    assert g==h
    top={((weight(m)-a)//g)%2:m for m in (hi,hi_other)}
    upper=set()
    for parity,m in enumerate((lo,lo_other)):
        upper.update(range(weight(m),weight(top[parity])+1,2*g))
    anchors=tuple(dict.fromkeys((lo,hi,lo_other,hi_other)))
    got={}
    for x,y in combinations(anchors,2):
        for t,m in interpolate(x,y):
            got.setdefault(t,m)
    assert got.keys()<=upper
    return Report(anchors,g,upper,got)
