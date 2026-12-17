"""Optional probe for Exact Matching instances in the public decision.py format.

Pass an existing trusted exact solver through fallback= for undecided targets.
No dynamic imports, external requests or edits to the upstream checkout.
"""
import argparse
import json
from pathlib import Path
import networkx as nx
from parity import analyze
from reserve import solve as reserve_solve

def solve(instance, *, depth=1, moduli=(2,3), fallback=None):
    if not isinstance(instance,dict) or set(instance)!={'n','edges','r'}:
        raise ValueError('expected n, edges, r')
    n,edges,t=instance['n'],instance['edges'],instance['r']
    if type(n)!=int or n<0 or type(t)!=int or not isinstance(edges,(tuple,list)):
        raise ValueError('invalid size, target or edge list')
    ids={}
    for i,e in enumerate(edges):
        if not isinstance(e,(tuple,list)) or len(e)!=3 or any(type(x)!=int for x in e):
            raise ValueError('invalid edge')
        a,b,c=e
        if a==b or min(a,b)<0 or max(a,b)>=n or c not in (0,1):
            raise ValueError('bad endpoint or colour')
        ids.setdefault((min(a,b),max(a,b),c),i)
    history=[]
    def done(state,route,witness=None):
        history.append(route)
        if state=='yes':
            if sorted(v for i in witness for v in edges[i][:2])!=list(range(n)):
                raise ArithmeticError('invalid input-edge cover')
            if sum(edges[i][2] for i in witness)!=t:
                raise ArithmeticError('wrong target')
        return {'verdict':state,'witness':witness,'stats':{'path':history}}
    if n%2 or not 0<=t<=n//2 or 2*len(ids)<n:
        return done('no','bounds')
    if n==0:
        return done('yes','empty',[])
    graph=nx.Graph()
    graph.add_nodes_from(range(n))
    graph.add_edges_from((a,b) for a,b,c in ids)
    if nx.is_bipartite(graph):
        left=set()
        for comp in nx.connected_components(graph):
            colour=nx.bipartite.color(graph.subgraph(comp))
            side={v for v in comp if colour[v]==0}
            if 2*len(side)!=len(comp):
                return done('no','component balance')
            left.update(side)
        l=sorted(left)
        r=sorted(set(range(n))-left)
        index={x:i for part in (l,r) for i,x in enumerate(part)}
        board=[(index[a],index[b],c) if a in left else (index[b],index[a],c) for a,b,c in ids]
        report=analyze(n//2,board)
        state,m=report.decide(t)
        if state=='no':
            return done('no','parity')
        if state=='yes':
            matched=[ids[min(l[i],r[j]),max(l[i],r[j]),c] for i,(j,c) in enumerate(m)]
            return done('yes','parity',sorted(matched))
        history.append('parity undecided')
    for d in moduli:
        if d>n//2:
            continue
        got,unk,_=reserve_solve(n,ids,d,depth=depth)
        if t in got:
            return done('yes',f'reserve {d}',sorted(ids[e] for e in got[t]))
        if t not in unk:
            return done('no',f'reserve {d}')
        history.append(f'reserve {d} undecided')
    if fallback is None:
        return done('unknown','stop')
    ans=fallback(instance)
    return done(ans['verdict'],'fallback',ans['witness'])

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('instance',type=Path)
    parser.add_argument('--depth',type=int,default=1)
    parser.add_argument('--moduli',type=int,nargs='*',default=[2,3])
    args=parser.parse_args()
    print(json.dumps(solve(json.loads(args.instance.read_text()),depth=args.depth,moduli=args.moduli)))
