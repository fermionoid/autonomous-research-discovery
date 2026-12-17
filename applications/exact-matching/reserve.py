"""A one-anchor residue lift with checkable conflict bounds on general graphs.

Vertices 0..n-1. Each edge is (u,v,color) with color 0/1. Opposite-color
parallel choices are allowed. Same-color duplicates are merged.
"""
from collections import defaultdict
from itertools import combinations
import networkx as nx

def tidy(edges):
    return frozenset((min(i,j),max(i,j),c) for i,j,c in edges)

def incident(edges):
    return {x for i,j,_ in edges for x in (i,j)}

def cost(edges):
    return sum(c for i,j,c in edges)

def best(n,edges,forced,sign):
    used=incident(forced)
    if 2*len(forced)!=len(used):
        return None
    g=nx.Graph()
    g.add_nodes_from(set(range(n))-used)
    for i,j,c in sorted(edges):
        if i in used or j in used:
            continue
        val=(1-c if sign==1 else c)
        if not g.has_edge(i,j) or val>g[i][j]['weight']:
            g.add_edge(i,j,weight=val,color=c)
    chosen=nx.max_weight_matching(g,maxcardinality=True)
    if len(chosen)*2!=len(g):
        return None
    return forced | tidy((i,j,g[i][j]['color']) for i,j in chosen)

def flips(a,b):
    by_vertex=defaultdict(list)
    for e in a^b:
        for v in e[:2]:
            by_vertex[v].append(e)
    left=set(a^b)
    while left:
        stack=[min(left)]
        changed=set()
        while stack:
            e=stack.pop()
            if e in left:
                left.remove(e)
                changed.add(e)
                for v in e[:2]:
                    stack.extend(by_vertex[v])
        yield cost(changed & b)-cost(changed & a),frozenset(changed)

def near(n,edges,start,sign,limit):
    """One witness per attainable cost up to limit units from start."""
    answers={}
    if limit<0:
        return answers
    a=cost(start)
    group=nx.Graph()
    group.add_nodes_from(range(n))
    group.add_edges_from((i,j) for i,j,c in edges)
    sizes=(1,) if nx.is_bipartite(group) else (1,2)
    todo=[(frozenset(),start,0)]
    visited={frozenset()}
    while todo:
        req,m,gap=todo.pop()
        answers.setdefault(cost(m),m)
        if gap>=limit:
            continue
        busy=incident(req)
        avail=[e for e in sorted(edges) if e[0] not in busy and e[1] not in busy]
        for size in sizes:
            for extra in combinations(avail,size):
                if m.issuperset(extra):
                    continue
                nxt=req.union(extra)
                if nxt in visited:
                    continue
                other=best(n,edges,nxt,sign)
                if other is None:
                    visited.add(nxt)
                    continue
                newgap=sign*(cost(other)-a)
                # Equal-price children can matter under a different parent.
                if gap<newgap<=limit:
                    visited.add(nxt)
                    todo.append((nxt,other,newgap))
    return answers

def potential(edges,d):
    """Test p_u + p_v = color (mod d), one component at a time."""
    adj=defaultdict(list)
    for i,j,c in edges:
        adj[i].append((j,c))
        adj[j].append((i,c))
    done=set()
    for root in adj:
        if root in done:
            continue
        for t in range(d):
            p={root:t}
            stack=[root]
            good=True
            while stack and good:
                u=stack.pop()
                for v,c in adj[u]:
                    x=(c-p[u])%d
                    if v in p and p[v]!=x:
                        good=False
                        break
                    if v not in p:
                        p[v]=x
                        stack.append(v)
            if good:
                done.update(p)
                break
        else:
            return False
    return True

def active_blocks(a,edges,d):
    """Every A-flip with nonzero gain mod d lies in one returned block."""
    pair={x:i for i,e in enumerate(sorted(a)) for x in e[:2]}
    contracted=nx.Graph()
    parts=defaultdict(set)
    for e in edges-a:
        p,q=sorted((pair[e[0]],pair[e[1]]))
        if p!=q:
            contracted.add_edge(p,q)
        parts[p,q].add(e)
    blocks=[set((min(i,j),max(i,j)) for i,j in block)
            for block in nx.biconnected_component_edges(contracted)]
    blocks.extend([{key} for key in parts if key[0]==key[1]])
    pairs=sorted(a)
    for block in blocks:
        local=set().union(*(parts[key] for key in block))
        refs={pairs[i] for key in block for i in key}
        if not potential(local|refs,d):
            yield frozenset(local),incident(refs)

def locate(n,edges,a,p,d):
    if not isinstance(d,int) or not 1<=d<=max(1,n//2):
        raise ValueError('modulus outside supported range')
    touched=[]
    core=set(a)
    for local,vertices in active_blocks(a,edges,d):
        core.update(local)
        touched.append([g for g,change in p if incident(change)&vertices])
    loss=max((sum(t) for t in touched),default=0)
    hits=max((t.count(d) for t in touched),default=0)
    return frozenset(core),loss,hits,len(touched)

def trim(a,m,d):
    """Keep fewer than d flips, without changing total cost mod d."""
    keep=[]
    seen={0:0}
    residue=0
    for g,change in flips(a,m):
        assert g>=0
        residue=(residue+g)%d
        if residue in seen:
            while len(keep)>seen[residue]:
                previous,_=keep.pop()
                del seen[previous]
        else:
            keep.append((residue,change))
            seen[residue]=len(keep)
    result=a
    for _,change in keep:
        result=result^change
    assert (cost(result)-cost(m))%d==0 and cost(result)<=cost(m)
    return result

def extend(a,y,p):
    occupied=incident(a^y)
    got={cost(y):y}
    for g,change in p:
        if not occupied.isdisjoint(incident(change)):
            continue
        for t,m in list(got.items()):
            got.setdefault(t+g,m^change)
    return got

def solve(n,edges,d,minimum=None,maximum=None,depth=2):
    """Report (witness map, unknown counts, diagnostics). All other counts absent.
    depth=None permits the full theoretical endpoint bound, potentially costly.
    """
    if type(n)!=int or n<0 or (depth is not None and (type(depth)!=int or depth<0)):
        raise ValueError('invalid n or depth')
    if type(d)!=int or not 1<=d<=max(1,n//2):
        raise ValueError('modulus outside supported range')
    edges=tidy(edges)
    if any(not (0<=i<j<n and c in (0,1)) or
           not all(type(v) is int for v in (i,j,c)) for i,j,c in edges):
        raise ValueError('invalid edges')
    low,high=[best(n,edges,frozenset(),s) for s in (1,-1)]
    if low is None:
        return {},set(),{'infeasible':True}
    def anchor(given,computed):
        if given is None:
            return computed
        x=tidy(given)
        if not (len(x)*2==n==len(incident(x)) and x<=edges and cost(x)==cost(computed)):
            raise ValueError('invalid extremal witness')
        return x
    a,b=anchor(minimum,low),anchor(maximum,high)
    lo,hi=cost(a),cost(b)
    if lo==hi:
        return {lo:a},set(),{'width':0}
    p=[(g,f) for g,f in flips(a,b) if g]
    assert min(g for g,_ in p)>0
    initial=extend(a,a,p)
    if len(initial)==hi-lo+1:
        return initial,set(),dict(width=hi-lo,initial_interval=True,
                                  search_from_min=0,search_from_max=0)
    core,R,K,active=locate(n,edges,a,p,d)
    f=sum(g==d for g,_ in p)
    others=[g for g,_ in p if g!=d]
    H=max(others,default=1)
    bound=(d-1)*R
    tail=bound+((d-1)*H if others else 0)
    enough=max(0,f-(d-1)*K)>=H-1
    core_width=cost(best(n,core,frozenset(),-1))-lo
    probe=min(bound,core_width)
    limit=min(probe,depth if depth is not None else probe)
    starts=near(n,core,a,1,limit)
    residues={}
    for t,y in sorted(starts.items()):
        residues.setdefault((t-lo)%d,trim(a,y,d))
    got={lo:a,hi:b}
    for y in residues.values():
        got.update(extend(a,y,p))
    possible=set(range(lo,hi+1))
    for t in range(lo,hi+1):
        r=(t-lo)%d
        if r in residues:
            if t<cost(residues[r]):
                possible.remove(t)
        elif t<=lo+limit or limit>=probe:
            possible.remove(t)
    if enough and limit>=probe:
        assert all(t>hi-tail for t in possible-got.keys())
    # Search just far enough to classify the unresolved high targets.
    unresolved=possible-got.keys()
    need=hi-min(unresolved) if unresolved else 0
    high_limit=min(need,depth if depth is not None else need)
    if unresolved:
        top=near(n,edges,b,-1,high_limit)
        got.update(top)
        possible-=set(range(hi-high_limit,hi+1))-top.keys()
    assert got.keys()<=possible
    return got,possible-got.keys(),dict(width=hi-lo,active=active,R=R,K=K,
        gain_d=f,H=H,low_bound=probe,tail=tail,certificate=enough,
        search_from_min=limit,search_from_max=high_limit)

def petals(t=5,d=3):
    """Strongly connected contraction, two unbounded endpoint gains, one exception."""
    if d<3 or t<3:raise ValueError
    n=t*(2*d-1)+1
    board={(i,i,0) for i in range(n)}
    a=set(board)
    b=set()
    for i in range(t):
        local=[i]+list(range(t+i*(d-1),t+(i+1)*(d-1)))
        outer=[i]+list(range(t*d+i*(d-1),t*d+(i+1)*(d-1)))
        b.update((u,v,1) for u,v in zip(local,local[1:]+[i]))
        b.update((u,u,0) for u in outer[1:])
        board.update((u,v,1) for u,v in zip(outer,outer[1:]+[(i+1)%t]))
        board.add((i,(i+1)%t,0))
    board.update({(0,n-1,1),(n-1,0,0)})
    b.add((n-1,n-1,0))
    board.update(b)
    def lift(rows):
        return tidy((u,n+v,c) for u,v,c in rows)
    return 2*n,lift(board),lift(a),lift(b)

if __name__=='__main__':
    n,e,a,b=petals()
    found,unknown,stats=solve(n,e,3,a,b)
    print('counts',sorted(found),'unknown',sorted(unknown),stats)
