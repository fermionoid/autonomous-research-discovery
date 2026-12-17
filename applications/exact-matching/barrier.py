"""Modular-cost ring with one bonus per marker. See pinning.md."""
from collections import Counter
from itertools import product
from math import comb, factorial, gcd
from examples import pin_ring
from parity import analyze, weight, interpolate
from worker import enumerate_perfect

def instance(k,q):
    n,e,stages=pin_ring(k,q)
    markers=[]
    for stage in stages:
        h=stage[0][0]
        markers.append(h)
        path=[h,*range(n,n+q),h]
        e.extend((i,i,0) for i in range(n,n+q))
        e.extend((i,j,1) for i,j in zip(path,path[1:]))
        n+=q
    assert len(e)==len(set((i,j) for i,j,c in e))
    return n,e,markers

def spectrum(k,q):
    """Keys are (red count, markers retained), values count matchings."""
    s=(k+1)//2
    ref=k*q-1
    out=Counter()
    for t in range(s+2):
        for j in range(k+1):
            if (not t and j) or (t>s and j!=k):continue
            ways=comb(k,j)*factorial(t)**k
            if j: ways*=comb(s,t-1)**j
            if j<k: ways*=comb(s,t)**(k-j)
            for z in range(k-j+1):
                out[ref+q*(t*k-2*j+z)+t,k-j-z]+=ways*comb(k-j,z)
    return out

def check_classes(counts,k,q,h):
    assert counts
    num=0
    for m in range(1,q+1):
        if gcd(m,q)!=1:continue
        for residue in range(m):
            vals=[x for x,r in counts if x%m==residue]
            if not vals:continue
            for endpoint in (min(vals),max(vals)):
                assert max(r for x,r in counts if x==endpoint)<=2*h+(m if m>=2 else 0)
                num+=1
    return num

def check_small(q):
    k=3
    n,e,marks=instance(k,q)
    got=[]
    for match in enumerate_perfect(n,e):
        w=weight(match)
        retained=sum(match[i][0]==i for i in marks)
        got.append((match,w,retained))
    assert Counter((w,r) for _,w,r in got)==spectrum(k,q)
    tests=0
    for i,j,c in e:
        for required in [True,False]:
            filtered={(w,r) for a,w,r in got if (a[i]==(j,c))==required}
            if filtered:
                tests+=check_classes(filtered,k,q,1)
    print('enumeration',k,q,'matchings',len(got),'constrained extrema',tests)

def verify_sharpness():
    # The class of x after h marker diagonals are forced. At one lap,
    # j=k-h-d and z<=d. Outside one lap the counting formula is enough.
    checks=0
    for h,m in product(range(11), range(3,24,2)):
        k=2*h+m
        for q in (m-1,2*m-1):
            for d in range(k-h+1):
                for z in range(d+1):
                    gain=q*(k-2*(k-h-d)+z)+1
                    assert gain%m or gain>0
                    checks+=1
    print('one-lap cases at equality',checks)

def check():
    for q in [2,3]:
        check_small(q)
    verify_sharpness()
    tests=0
    for k,q in product(range(3,26,2),range(2,12)):
        s=spectrum(k,q)
        x=k*q-1
        assert sum(v for (w,r),v in s.items() if w%q==x%q and w<=x)==1
        assert s[x,k]==1
        tests+=check_classes(s,k,q,0)
    print('formula checks: 120 parameter pairs, unpinned extrema',tests)
    for k,q in [(3,2),(5,3),(5,5),(7,2)]:
        n,e,marks=instance(k,q)
        report=analyze(n,e)
        x=k*q-1
        seen={w for w,r in spectrum(k,q)}
        assert report.witnesses.keys()<=seen<=report.upper
        a,b=report.anchors[:2]
        assert x not in dict(interpolate(a,b))
        if q==2:
            assert report.witnesses[x]==tuple((i,int((i,i,1) in e)) for i in range(n))
        else:
            assert x in report.unknown
        print('parity example',k,q,n,'target',x,'status',report.decide(x)[0])

if __name__=='__main__':
    check()
