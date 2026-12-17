"""Check the R5/R6-reverse files and summarize scores without network access."""
from reproduce import check, wilson, prompt, root
import csv

base = root / 'reverse'
order = '655656656556'

def main():
    five = (base/'R5.txt').read_text()
    six = (base/'R6.txt').read_text()
    addition = '对每个候选数学结构，反向寻找哪些更一般的原始问题，经过变量替换、分解或等价变换后，会自然产生这个结构。尝试写出具体的归约关系。'
    assert five == prompt(5) and six == five.replace('请按研究价值', addition+'请按研究价值')
    ids = [f'c{i:02d}' for i in range(1,13)]
    check(base/'raw', {i+'.md' for i in ids})
    with (base/'scores.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert [r['id'] for r in rows] == ids
    arms = {'5': [], '6': []}
    for r, arm in zip(rows, order):
        assert r['arm'] == arm
        raw = (base/'raw'/(r['id']+'.md')).read_text()
        assert r['evidence'] and r['evidence'] in raw, r['id']
        l1, l2 = int(r['L1plus_rank']), int(r['L2_rank'])
        assert l1 in range(4) and l2 in range(4) and (not l2 or 0 < l1 <= l2)
        arms[arm].append((bool(l2), l2 == 1, bool(l1)))
    for j, metric in enumerate(('L2 top3', 'L2 first', 'L1+ top3')):
        a,b = [[int(x[j]) for x in arm] for arm in arms.values()]
        diff = [y-x for x,y in zip(a,b)]
        print(metric, 'R5', wilson(sum(a),6), 'R6', wilson(sum(b),6))
        print('R6 - R5',diff,f'{sum(diff)/6:+.1%}')
        if j==0:
            print('Stability and improvement:',sum(b)>=5 and sum(diff)>=2)
if __name__ == '__main__':
    main()
