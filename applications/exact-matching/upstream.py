"""Optional integration check. Point PYTHONPATH at upstream research/."""
from fixed_group import Group
from adaptive import chain, decide, make_group_oracle
from reserve import locate, flips, solve, cost
from worker import enumerate_perfect

def main():
    lookup=make_group_oracle(Group)
    checks=0
    for t,d in [(2,3),(3,3),(4,3),(2,4),(3,5),(5,3)]:
        n,e,a,b=chain(t,d)
        board=[(i,j-n//2,c) for i,j,c in e]
        m=list(enumerate_perfect(n//2,board))
        actual={sum(c for _,c in x) for x in m}
        assert actual=={d*i+j for i in range(t+1) for j in range(2)}
        assert locate(n,e,a,list(flips(a,b)),d)[1]==d*t+1
        _,unknown,_=solve(n,e,d,a,b,depth=0)
        assert d+2 in unknown
        for target in range(d*t+2):
            state,w,method=decide(n,e,target,d,lookup,anchors=(a,b),cap=0)
            assert state==('yes' if target in actual else 'no')
            if state=='yes': assert cost(w)==target
            if state=='no': assert method=='missing residue'
            checks+=1
    print('chain targets',checks)
    # Force the residue-to-exact step: one gain-1 exception conflicts with a
    # gain-3 petal. The main extrema only provide multiples of three.
    from reserve import petals
    n,e,a,b=petals(5,3)
    tally={}
    for t in range(16):
        state,w,method=decide(n,e,t,3,lookup,anchors=(a,b),cap=0)
        assert state==('no' if t%3==2 else 'yes')
        if w is not None: assert cost(w)==t
        tally[method]=tally.get(method,0)+1
    assert tally.get('lift',0)>0
    print('petal targets',tally)
if __name__=='__main__':
    main()
