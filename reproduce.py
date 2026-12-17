"""Rebuild the prompts, verify raw files, and summarize human labels. Offline."""
from pathlib import Path
import csv, hashlib, math, sys
root = Path(__file__).resolve().parent
order = '511515515115'
pilot = root/'pilot'
rep = root/'replication'

def prompt(strategy):
    p = (pilot/'protocol.md').read_text()
    intro = p.split('## 公共开头')[1].split('## 单条增补')[0].strip()
    addition = p.split('## 单条增补')[1].split('## 公共结尾')[0].strip().splitlines()[int(strategy)-1]
    return intro + addition.split('. ',1)[1] + p.split('## 公共结尾')[1].strip()

def check(folder, names):
    manifest = (folder/'SHA256SUMS').read_text().splitlines()
    assert len(manifest)==len(names)
    for line in manifest:
        digest, name = line.split()
        names.remove(name)
        assert hashlib.sha256((folder/name).read_bytes()).hexdigest() == digest, name
    assert not names

def wilson(k,n):
    z = 1.95996398454
    mid = (k+z*z/2)/(n+z*z)
    span = z*math.sqrt(k*(n-k)/n+z*z/4)/(n+z*z)
    return f'{k}/{n} ({k/n:.1%}, 95% Wilson {max(0,mid-span):.1%}–{min(1,mid+span):.1%})'

if __name__ == '__main__':
    if len(sys.argv)>1:
        print(prompt(sys.argv[1]))
        sys.exit()
    ids = [f'b{i:02d}' for i in range(1,13)]
    check(pilot, {f'r{i}.md' for i in range(1,7)})
    check(rep/'raw', {i+'.md' for i in ids})
    with (rep/'scores.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert [r['id'] for r in rows] == ids
    hits = {'1':[], '5':[]}
    for i,(row,arm) in enumerate(zip(rows,order)):
        rank = int(row['L2_rank'])
        level = int(row['level'])
        assert row['arm']==arm and rank in range(4) and level in range(6)
        assert (level>=2)==bool(rank)
        assert row['evidence'] in (rep/'raw'/(row['id']+'.md')).read_text()
        hits[arm].append((bool(rank),rank==1,level>=1))
    print('18 files verified. Pilot excluded.')
    for arm, results in hits.items():
        for metric, col in zip(('L2 top3','L2 first','L1+ top3'),zip(*results)):
            print('R'+arm,metric,wilson(sum(col),len(col)))
    diff = [int(a[0])-int(b[0]) for a,b in zip(hits['5'],hits['1'])]
    print('Paired differences R5 - R1:', diff)
    print('Difference:',f'{sum(diff)/len(diff):+.1%}')
    print('Stability criterion:',sum(h[0] for h in hits['5'])>=5 and sum(diff)>=2)
