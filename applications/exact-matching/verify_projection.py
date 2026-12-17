"""Independent finite checks of the arithmetic projection lemma."""
from itertools import product
from math import lcm
import random
from projection import cutoff,projection,from_residue

def run():
    families=instances=0
    for d in range(1,8):
        period=lcm(*range(1,d+1))
        c=cutoff(d)
        for counts in product(range(4), repeat=d):
            small=[i+1 for i,k in enumerate(counts) for _ in range(k)]
            v=1+sum(small)%d
            j=(max(0,period+c-sum(small))+v-1)//v
            items=small+[v]*j
            families+=1
            for t in range(sum(items)-period,c-1,-period):
                selected=projection(items,t,d)
                assert len(set(selected))==len(selected)
                assert all(0<=idx<len(items) for idx in selected)
                assert sum(items[idx] for idx in selected)==t
                instances+=1
    rng=random.Random(20261217)
    for d in range(2,11):
        period=lcm(*range(1,d+1))
        c=cutoff(d)
        for _ in range(30):
            items=[rng.randint(1,d) for _ in range(period+c+5)]
            rng.shuffle(items)
            t=sum(items)-period*rng.randint(1,(sum(items)-c)//period)
            indices=projection(items,t,d)
            assert sum(items[idx] for idx in indices)==t
            instances+=1
    for d in range(3,11):
        c=cutoff(d)
        L=lcm(*range(1,d+1))
        attainable=1
        for _ in range(2*(L+c)):
            for x in (d,d-1):
                attainable |= attainable<<x
        assert not (attainable>>(c-1))&1 and (attainable>>(c-1+L))&1
    sizes=(3,2,3,2)
    a=tuple((i,0) for i in range(sum(sizes)))
    b=[]
    for x in sizes:
        i=len(b)
        b.extend((i+(k+1)%x,1) for k in range(x))
    b=tuple(b)
    for wit,t in [(b,4),(a,6)]:
        m=from_residue(a,b,wit,t,3)
        assert set(col for col,_ in m)==set(range(10))
        assert all(p in (a[i],b[i]) for i,p in enumerate(m))
    print('count vectors',families,'legal projections',instances,'sharpness checks',8,'witness lifts',2)
if __name__=='__main__':
    run()
