"""Construct an exact level from a congruent witness under two local gain bounds."""
from math import lcm
from parity import cycles, weight

def cutoff(d):
    if d<1:
        raise ValueError('positive gain bound required')
    return (d-1)*(d-2)

def projection(items, target, d):
    """Indices summing to target. The caller supplies a multiple-of-L gap."""
    items=tuple(items)
    if any(not 1<=x<=d for x in items):
        raise ValueError('gain outside range')
    gap=sum(items)-target
    if gap==0 and target>=0:
        return list(range(len(items)))
    if target<cutoff(d) or gap<=0 or gap%lcm(*range(1,d+1)):
        raise ValueError('target outside the proved range')
    if not target:
        return []
    buckets={}
    for j,x in enumerate(items):
        buckets.setdefault(x,[]).append(j)
    # d is the global bound; v is the reserved denomination.
    v=next(x for x,js in buckets.items() if len(js)>=d-1-int(x==d))
    reserve=buckets.pop(v)
    rest=[j for js in buckets.values() for j in js]
    packets=[]
    while len(rest)>=v:
        seen={0:0}
        total=0
        for k,j in enumerate(rest[:v],1):
            total=(total+items[j])%v
            if total in seen:
                i=seen[total]
                packets.append(rest[i:k])
                del rest[i:k]
                break
            seen[total]=k
        else:
            raise AssertionError('missing prefix collision')
    indices=rest[:]
    need=target-sum(items[j] for j in indices)
    assert need>=0 and need%v==0
    for packet in packets:
        if need<=v*len(reserve):
            break
        need-=sum(items[j] for j in packet)
        indices.extend(packet)
    assert 0<=need<=v*len(reserve) and need%v==0
    indices.extend(reserve[:need//v])
    assert sum(items[j] for j in indices)==target and len(set(indices))==len(indices)
    return indices

def from_residue(minimum, maximum, witness, target, d):
    """Bipartite witness conversion, independent of the residue search.
    The bound need only hold along the comparison actually used.
    """
    lo,hi=weight(minimum),weight(maximum)
    if not lo+cutoff(d)<=target<=hi-cutoff(d):
        raise ValueError('target outside central interval')
    if weight(witness)==target:
        return witness
    sign=1 if weight(witness)>target else -1
    start=minimum if sign==1 else maximum
    exchange=[(sign*cost,rows) for cost,rows in cycles(start,witness) if cost]
    use=projection([x for x,_ in exchange],sign*(target-weight(start)),d)
    matched=list(start)
    for i in use:
        for j in exchange[i][1]:
            matched[j]=witness[j]
    assert weight(matched)==target
    return tuple(matched)
