"""Produce the finite verification plan used in this study."""
import json
def specs():
    for kind,n,parts in [('all',1,1),('all',2,1),('all',3,16),('partial',4,16),('complete',5,8)]:
        for i in range(parts):
            yield dict(kind=kind,n=n,index=i,parts=parts)
    for n in (6,7,8,9):
        for j in range(4):
            yield dict(kind='random',n=n,count=400,seed=1000*n+j)
    for k in (3,5,7):
        for q in (2,3,4,5):
            yield dict(kind='ring',k=k,q=q)
if __name__=='__main__':
    print(json.dumps(dict(items=list(specs()),workers=4),indent=2))
