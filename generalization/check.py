"""Offline reconstruction and descriptive paired analysis for the four-case study."""
import csv
from collections import Counter
import hashlib
import json
import sys
from pathlib import Path

folder = Path(__file__).resolve().parent
cfg = json.loads((folder / 'design.json').read_text())
cases = 'ABCD'
names = ['球面与着色', '三角形与等差数列', '秩一和与分割', '熵与投影']
arms = '56'
ids = [f'd{i:02d}' for i in range(1,25)]

def design():
    pairs = cfg['ids']
    order = cfg['order']
    assert len(pairs)==12
    assert all(pairs.count(c)==3 for c in cases)
    assert all(sorted(order[i:i+2])==list(arms) for i in range(0,24,2))
    assert len(order)==24
    return {k:(pairs[i//2],order[i]) for i,k in enumerate(ids)}

def prompt(key):
    case,arm=design()[key]
    return cfg['pre']+cfg['cases'][cases.index(case)]+cfg['strategies'][arm]+cfg['end']

def raw(key):
    return (folder/'raw'/(key+'.md')).read_bytes()

def verify():
    checksum=(folder/'raw/SHA256SUMS').read_text().splitlines()
    assert len(checksum)==24
    assert {f'{hashlib.sha256(raw(k)).hexdigest()}  {k}.md' for k in ids}==set(checksum)
    with (folder/'scores.csv').open(encoding='utf-8',newline='') as file:
        rows=list(csv.DictReader(file))
    assert [r['id'] for r in rows]==ids
    labels={}
    for r in rows:
        k=r['id']
        a,b=int(r['L1plus_rank']), int(r['L2_rank'])
        assert 0<=a<=3 and 0<=b<=3 and (not b or 0<a<=b),k
        assert r['evidence'] and r['evidence'] in raw(k).decode(), k
        labels[k]=(int(b>0),int(b==1),int(a>0))
    return labels

def summarize(labels):
    groups=design()
    for m,title in enumerate(['L2 top 3','L2 first','L1+ top 3']):
        print(title)
        total=Counter()
        for case,name in zip(cases,names):
            matched=[]
            for i in range(0,len(ids),2):
                pair=ids[i:i+2]
                if groups[pair[0]][0]!=case: continue
                matched.append(tuple(labels[k][m] for k in sorted(pair,key=lambda k:groups[k][1])))
            assert len(matched)==3
            l,r=map(sum,zip(*matched))
            total.update(matched)
            print(name,'R5',l,'R6',r,'difference',r-l)
        left=total[1,0]+total[1,1]
        right=total[0,1]+total[1,1]
        print('R5',left,'R6',right,'difference',f'{(right-left)/12:+.1%}')
        print('R5 only',total[1,0],'R6 only',total[0,1],'both',total[1,1],'neither',total[0,0])
        if m==0:
            better=sum(sum(labels[k][0]*(1 if arm=='6' else -1)
                           for k,(c,arm) in groups.items() if c==case)>0 for case in cases)
            print('R6 wins',better,'of 4. Criterion met:', better>=3 and right-left>=3)

if __name__=='__main__':
    if len(sys.argv)>1:
        print(prompt(sys.argv[1]))
    else:
        summarize(verify())

def sensitivity(labels):
    print('Post-hoc L2 sensitivity, R5/R6')
    for description, add, remove in [
        ('No join equivalence', [], ['d07','d12','d21']),
        ('Also count reverse extremal constructions', ['d04','d16','d17'], []),
        ('No stable-subgraph inference', [], ['d01','d13']),
        ('Both construction expansion and join exclusion', ['d04','d16','d17'], ['d07','d12','d21'])]:
        hit = {k for k,v in labels.items() if v[0]}
        hit.update(add)
        hit.difference_update(remove)
        print(description, [sum(design()[k][1]==a for k in hit) for a in arms])

if __name__=='__main__' and len(sys.argv)==1:
    sensitivity(verify())
