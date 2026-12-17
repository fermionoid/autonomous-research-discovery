"""Two enumerations to check the hexagon visibility criterion."""
from itertools import combinations, product
from math import gcd

def summary(u,v,lo,hi,a,b):
    m=a+b
    s=u-v
    if hi-lo+1<m:
        return ('short',lo,hi)
    return ('wide',max(lo,min(1-a,s+1-b)),min(hi,max(b-1,s+a-1)))

def product_points(u,v,lo,hi):
    z=min(u-hi,v+lo)
    p,q=v+lo-z,u-hi-z
    pts={(0,0)}
    for count,choices in [(hi-p,[(1,0)]),(-lo-q,[(0,1)]),(z,[(1,1)]),
                          (p,[(1,0),(1,1)]),(q,[(0,1),(1,1)])]:
        assert count>=0
        for _ in range(count):
            pts|={(x+i,y+j) for x,y in pts for i,j in choices}
    return pts

def check(limit=10):
    shapes=tests=collisions=0
    for u,v in product(range(limit+1),repeat=2):
        s=u-v
        frames={}
        for lo,hi in product(range(-v,min(0,s)+1),range(max(0,s),u+1)):
            pts={(x,y) for x in range(u+1) for y in range(v+1) if lo<=x-y<=hi}
            assert pts==product_points(u,v,lo,hi)
            frames[lo,hi]=pts
        shapes+=len(frames)
        for a,b in combinations(range(1,9),2):
            if gcd(a,b)>1 or b==2*a:
                continue
            keys={}
            reverse={}
            for (lo,hi),pts in frames.items():
                key=summary(u,v,lo,hi,a,b)
                spectrum=frozenset(a*x+b*y for x,y in pts)
                assert keys.setdefault(key,spectrum)==spectrum
                assert reverse.setdefault(spectrum,key)==key
                tests+=1
            collisions+=len(frames)-len(reverse)
    print(shapes,'hexagons;',tests,'labelled spectra;',collisions,'redundant descriptions')
if __name__=='__main__':
    check()
