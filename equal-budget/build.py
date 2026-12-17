"""Rebuild the predeclared dispatch order and individual prompts, offline."""
import csv, json, random, hashlib, sys
from pathlib import Path
base = Path(__file__).resolve().parent
cfg = json.loads((base.parent/'generalization/design.json').read_text())
def make_prompt(case, arm):
    if case=='E':
        return (base.parent/f'reverse/R{arm}.txt').read_text()
    return cfg['pre']+cfg['cases']['ABCD'.index(case)]+cfg['strategies'][arm]+cfg['end']
def generate():
    rng=random.Random(202612170849)
    result=[]
    for r in range(1,4):
        cases=list('ABCDE')
        rng.shuffle(cases)
        for c in cases:
            jobs=[(g,i,a) for g in ('55','66','56') for i,a in enumerate(g,1)]
            rng.shuffle(jobs)
            for g,i,a in jobs:
                raw=make_prompt(c,a)
                result.append(dict(id=f'e{len(result)+1:02d}',case=c,round=str(r),pair=g,slot=str(i),arm=a,sha256=hashlib.sha256(raw.encode()).hexdigest()))
    return result
def read_plan():
    with (base/'schedule.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert rows==generate()
    return rows
if __name__=='__main__':
    if sys.argv[1]=='--init':
        rows=generate()
        with (base/'schedule.csv').open('x',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
    else:
        row=next(r for r in read_plan() if r['id']==sys.argv[1])
        print(make_prompt(row['case'],row['arm']),end='')
