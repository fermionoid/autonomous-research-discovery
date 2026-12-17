"""Offline analysis of two-agent portfolios. No model calls."""
import csv, hashlib, itertools, json, statistics, sys
from collections import defaultdict
from pathlib import Path
from build import base, read_plan, make_prompt

arms = ('55','66','56')
metrics = ('target', 'first', 'family', 'both')
def digest(data):
    return hashlib.sha256(data).hexdigest()

def read_answers():
    rows=read_plan()
    audit=json.loads((base/'audit.json').read_text())
    assert ' '.join(audit['order_reported']).split()==[r['id']+'='+r['case']+r['arm'] for r in rows]
    files={p.stem for p in (base/'raw').glob('*.md')}
    assert files=={r['id'] for r in rows}
    sums = (base/'raw/SHA256SUMS').read_text().splitlines()
    assert len(sums)==len(rows)
    results={}
    for row in rows:
        k=row['id']
        assert row['sha256']==digest(make_prompt(row['case'],row['arm']).encode())
        body=(base/'raw'/(k+'.md')).read_bytes()
        assert body.strip() and f'{digest(body)}  {k}.md' in sums,k
        row['text']=body.decode()
        row['code']=digest(b'private-study-v1/'+body)[:12]
        assert row['code'] not in results
        results[row['code']]=row
    return results

def anonymous(rows, out):
    out.mkdir(parents=True,exist_ok=True)
    for case in 'ABCDE':
        items=[(c,r) for c,r in sorted(rows.items()) if r['case']==case]
        assert len(items)==18
        (out/(case+'.md')).write_text('\n\n'.join('## '+c+'\n\n'+r['text'] for c,r in items)+'\n')

def load_scores(results, path):
    with path.open() as f:
        labels=list(csv.DictReader(f))
    assert len(labels)==len(results)
    bykey={}
    for score in labels:
        code=score['code']
        r=results[code]
        a,b=int(score['family']),int(score['target'])
        assert 0<=a<=3 and 0<=b<=3 and (not b or a<=b and a>0),code
        assert score['excerpt'].strip() and score['excerpt'] in r['text'],code
        assert code not in bykey
        bykey[code]=dict(r,family=a,target=b)
    assert set(results)==set(bykey)
    return list(bykey.values())

def assess(pair,metric):
    hits=sum(x['target']>0 for x in pair)
    if metric=='target': return int(hits>=1)
    if metric=='first': return int(any(x['target']==1 for x in pair))
    if metric=='family': return int(any(x['family'] for x in pair))
    if metric=='both': return int(hits==2)
    raise ValueError(metric)

def blocks(rows):
    grouped=defaultdict(list)
    for r in rows:grouped[r['case'],int(r['round'])].append(r)
    assert len(grouped)==15
    for k,g in sorted(grouped.items()):
        assert len(g)==6
        pairs={a:sorted([r for r in g if r['pair']==a],key=lambda r:r['slot']) for a in arms}
        for a,p in pairs.items():
            assert len(p)==2 and ''.join(z['arm'] for z in p)==a
        yield k,pairs

def overlap_average(pairs):
    members=sum(pairs.values(),[])
    out={}
    for arm in arms:
        candidates=[p for p in itertools.combinations(members,2) if ''.join(sorted(r['arm'] for r in p))==arm]
        assert len(candidates)==(9 if arm=='56' else 3)
        out[arm]=statistics.mean(assess(p,'target') for p in candidates)
    return out

def summarize(rows):
    allblocks=list(blocks(rows))
    def report(cases):
        bs=[(k,p) for k,p in allblocks if k[0] in cases]
        out={}
        for metric in metrics:
            out[metric]=[sum(assess(p[a],metric) for k,p in bs) for a in arms]
        out['all_pairs_pct']=[round(100*statistics.mean(overlap_average(p)[a] for k,p in bs),2) for a in arms]
        print(cases,'n=',len(bs),'[55,66,56]',out)
        if len(cases)>1 or cases=='E':
            for a in arms[:2]:
                diffs=[assess(p['56'],'target')-assess(p[a],'target') for k,p in bs]
                w,l=diffs.count(1),diffs.count(-1)
                print('56 vs',a,'wins/ties/losses:',w,diffs.count(0),l)
        return out
    bycase=[report(c)['target'] for c in 'ABCD']
    total=report('ABCD')['target']
    print('Practical criterion:',all(total[2]-total[i]>=2 and sum(s[2]>s[i] for s in bycase)>=2 for i in (0,1)))
    report('E')
    for a in arms:
        t=[len(r['text']) for r in rows if r['pair']==a and r['case'] in 'ABCD']
        print('Output characters',a,'n',len(t),'median',statistics.median(t),'total',sum(t))

def table(rows):
    content=['|案例与轮次|R5 + R5|R6 + R6|R5 + R6|','|---|---|---|---|']
    for (c,n),pairs in blocks(rows):
        cells=[]
        for a in arms:
            cells.append(' · '.join('[{id}](raw/{id}.md) {result}'.format(**x,result=('L2.'+str(x['target']) if x['target'] else 'L1' if x['family'] else 'L0')) for x in pairs[a]))
        content.append('|'+c+str(n)+'|'+'|'.join(cells)+'|')
    return '\n'.join(content)

if __name__=='__main__':
    answers=read_answers()
    if len(sys.argv)>1 and sys.argv[1]=='--anonymous':
        anonymous(answers,Path(sys.argv[2]))
    else:
        scored=load_scores(answers,base/'scores.csv')
        print(table(scored) if '--table' in sys.argv else '90 prompts and responses verified')
        summarize(scored)
