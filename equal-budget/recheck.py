"""Second, arm-masked reading. Recompute without replacing the primary labels."""
from check import base, read_answers, load_scores, blocks, assess, arms

def measure():
    ans=read_answers()
    primary=load_scores(ans,base/'scores.csv')
    second=load_scores(ans,base/'recheck.csv')
    lookup={r['code']:r for r in second}
    for case in ['A','B','C','D','ABCD','E','ABCDE']:
        sub=[r for r in primary if r['case'] in case]
        changed=[r for r in sub if bool(r['target'])!=bool(lookup[r['code']]['target'])]
        print(case,'agreement',len(sub)-len(changed),'/',len(sub),
              'secondary L2',[sum(assess(p[g],'target') for (c,i),p in blocks(second) if c in case) for g in arms])
        if len(case)==1:
            for r in changed:
                print(r['id'],r['target'],'->',lookup[r['code']]['target'])
    for name,rows in [('primary',primary),('recheck',second)]:
        print(name,'L2 first',[sum(assess(p[g],'first') for (c,i),p in blocks(rows) if c in 'ABCD') for g in arms])
    for mode in ('intersection','union'):
        lab=[]
        for r in primary:
            x,y=r['target'],lookup[r['code']]['target']
            vote=(x and y) if mode=='intersection' else (x or y)
            lab.append(dict(r,target=vote))
        print(mode,[sum(assess(p[g],'target') for (c,i),p in blocks(lab) if c in 'ABCD') for g in arms])
if __name__=='__main__':
    measure()

def render():
    answers=read_answers()
    refs=load_scores(answers,base/'scores.csv')
    with (base/'recheck.csv').open() as f:
        import csv
        other={r['code']:r for r in csv.DictReader(f)}
    lines=['# 评阅对照','', '初评与复评栏为完整命中（L2）的第一项题号，横线表示未达到。点击编号可读原始回答。代码是本次盲化使用的内容哈希前缀。']
    for case in 'ABCDE':
        lines.extend(['','## '+case,'','|原文|组合|代码|初评|复评|复评依据|','|---|---|---|---|---|---|'])
        for r in sorted(refs,key=lambda v:v['id']):
            if r['case']!=case:continue
            j=other[r['code']]
            tag=r['id']
            lines.append(f"|[{tag}](raw/{tag}.md)|{r['pair']}|`{r['code']}`|{r['target'] or '—'}|{int(j['target']) or '—'}|{j['reason'].replace('|','/')}|")
    return '\n'.join(lines)+'\n'
