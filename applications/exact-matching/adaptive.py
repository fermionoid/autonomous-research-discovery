"""Turn a single residue query into a certified exact matching or a small search.

The callback is trusted for negative answers. Positive answers are checked.
Only make_group_oracle needs the fixed_group module from the public repository.
"""
from reserve import best, cost, extend, flips, incident, near, tidy, trim

def decide(n, edges, target, d, residue, *, anchors=None, cap=1):
    """Return (verdict, matching or None, reason). Set cap=None for full search.
    The residue callback receives (n, clean_edges, d, desired_cost_mod_d).
    A None answer means *proved impossible*, never an inconclusive response.
    """
    if type(n)!=int or n<0 or type(d)!=int or d<1 or type(target)!=int:
        raise ValueError('bad input')
    if cap is not None and (type(cap)!=int or cap<0):
        raise ValueError('negative cap')
    edges=tidy(edges)
    if any(not (0<=u<v<n and c in (0,1)) or not all(type(x) is int for x in (u,v,c))
           for u,v,c in edges):
        raise ValueError('bad edge')
    def checked(m):
        m=tidy(m)
        if not (m<=edges and n==len(incident(m))==2*len(m)):
            raise ValueError('invalid matching')
        return m
    a=best(n,edges,frozenset(),1)
    if a is None:
        return 'no',None,'unmatchable'
    b=best(n,edges,frozenset(),-1)
    lo,hi=cost(a),cost(b)
    if not lo<=target<=hi:
        return 'no',None,'outside'
    if anchors is not None:
        a,b=map(checked,anchors)
        if (cost(a),cost(b))!=(lo,hi):
            raise ValueError('non-extremal anchor')
    p=[(g,c) for g,c in flips(a,b) if g]
    naive=extend(a,a,p)
    if target in naive:
        return 'yes',naive[target],'extremes'
    raw=residue(n,edges,d,target%d)
    if raw is None:
        return 'no',None,'missing residue'
    m=checked(raw)
    if (cost(m)-target)%d:
        raise ValueError('wrong residue')
    if cost(m)==target:
        return 'yes',m,'direct'
    # Zero-residue packets may be removed from this same witness.
    y=trim(a,m,d)
    lifted=extend(a,y,p)
    if target in lifted:
        return 'yes',lifted[target],'lift'
    # A cheaper target than y is near the minimum under the true conflict
    # promise. Failure above y puts it near the maximum under the same promise.
    bottom=target<cost(y)
    distance=target-lo if bottom else hi-target
    if cap is not None and distance>cap:
        return 'unknown',None,'depth cap'
    values=near(n,edges,a if bottom else b,1 if bottom else -1,distance)
    return ('yes' if target in values else 'no'),values.get(target),('low' if bottom else 'high')

def make_group_oracle(Group):
    """Bipartite boards numbered with the two shores consecutive, equal size."""
    def lookup(n, edges, d, residue):
        if n%2 or any(not u<n//2<=v for u,v,_ in edges):
            raise ValueError('use consecutive shores')
        tags=[(u,v-n//2,(c,)) for u,v,c in sorted(edges)]
        found=Group((d,)).find_matching(n//2,tags,(residue,))
        if found is None:
            return None
        return [(u,v+n//2,c) for u,v,(c,) in found]
    return lookup

def chain(t=4,d=3):
    """One active block with true conflict 1 but block estimate dt+1."""
    if t<1 or d<3:
        raise ValueError
    # u=0 and v=1. A switch u-v-u gains 1. Every local directed cycle
    # x_i -> y_i -> ... -> x_i gains d; a bypass u -> ... -> v -> u gains d.
    n=2+t*(d+1)+(d-2)
    a=[(j,j,0) for j in range(n)]
    local=[(0,1,0),(1,0,1)]
    path=[0]+list(range(2+t*(d+1),n))+[2]
    other=[(i,j,1) for i,j in zip(path,path[1:])]
    for h in range(t):
        x=2+h*(d+1)
        block=list(range(x,x+d+1))
        local.extend((i,j,int(i!=x)) for i,j in zip(block,block[1:]+[x]))
        other.append((x+1,x+d+1 if h+1<t else 1,0))
    used={i for i,j,c in local}
    def convert(es):
        return tidy((i,n+j,c) for i,j,c in es)
    return 2*n,convert(a+local+other),convert(a),convert(local+[e for e in a if e[0] not in used])
