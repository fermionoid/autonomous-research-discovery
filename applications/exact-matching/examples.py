"""Explicit red/blue examples; row and column labels use the same integers."""
from itertools import product

def single_end(t):
    if t<3:
        raise ValueError('t >= 3')
    edges=[(i,i,0) for i in range(2*t)]
    for i in range(t):
        edges.extend([(i,t+i,1),(t+i,i,1),(i,(i+1)%t,int(i==0))])
    return 2*t,edges

def pin_ring(k,q):
    """Return n, colored edges and the stages of routes. See pinning.md."""
    if k<3 or k%2==0 or q<2:
        raise ValueError('odd k >= 3, q >= 2')
    s=(k+1)//2
    stages=[]
    edges=[]
    n=0
    for i in range(k):
        stage=[]
        for j in range(s+1):
            count=q+(int(j>0)-int(j==0))*int(i==0)
            path=list(range(n,n+count))
            n+=count
            stage.append(path)
            edges.extend((a,a,int(j==0)) for a in path)
            edges.extend((a,b,int(j!=0)) for a,b in zip(path,path[1:]))
        stages.append(stage)
    for i,stage in enumerate(stages):
        for j,p in enumerate(stage):
            edges.extend((p[-1],r[0],int(j!=0)) for r in stages[(i+1)%k])
    return n,edges,stages

def exact_spectrum(k,q):
    # The number of traversals through each stage is the same. Any chosen
    # equally sized collections of routes can be connected by bijections.
    s=(k+1)//2
    x=k*q-1
    levels={x}
    for t in range(1,s+2):
        for longs in (range(k+1) if t<=s else [k]):
            levels.add(x+q*(t*k-2*longs)+t)
    return levels

def gaps(d):
    """A sharp central boundary for d >= 3, via disjoint even cycles."""
    from math import lcm
    if d<3:
        raise ValueError
    c=(d-1)*(d-2)
    period=lcm(*range(1,d+1))
    # c-1+period is representable. This is one finite choice of multiplicities.
    copies=2*(period+c)
    return [d,d-1]*copies
