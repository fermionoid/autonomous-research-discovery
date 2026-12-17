"""Additional summaries. Interpret pair overlap as wording only."""
import csv
import re
from statistics import mean
from check import arms, assess, base, blocks, load_scores, read_answers

def flag_variants(rows):
    with (base/'scores.csv').open() as file:
        flags={r['code']:r['flag'] for r in csv.DictReader(file)}
    for variant in ('-base-', 'A','B','D','BD','ABD'):
        data=[]
        for row in rows:
            r=row.copy()
            flag=flags[r['code']]
            if flag!='-' and flag in variant:
                r['target']=0 if flag=='D' else r['family']
            data.append(r)
        print(variant,[sum(assess(p[g],'target') for (c,i),p in blocks(data) if c!='E')
                       for g in arms])

def phrases(text):
    # Retain runs of Han characters; do not splice across TeX or punctuation.
    return {s[j:j+3] for s in re.findall(r'[一-鿿]{3,}',text) for j in range(len(s)-2)}

def distance(x,y):
    a,b=phrases(x),phrases(y)
    return 1-len(a&b)/len(a|b)

def diagnostics(rows):
    flag_variants(rows)
    for c in ['A','B','C','D','ABCD','E']:
        print(c,'mean response trigram distance', [round(mean(
             distance(p[g][0]['text'],p[g][1]['text'])
             for (case,i),p in blocks(rows) if case in c),4) for g in arms])
    for c in ['A','B','C','D','ABCD','E']:
        for a in '56':
            arm=[r for r in rows if r['case'] in c and r['arm']==a]
            print(c,a,len(arm),'L2',sum(x['target']>0 for x in arm),
                  'L2 first',sum(x['target']==1 for x in arm))
    for case in 'ABCD':
        print('Without',case,[sum(assess(p[a],'target') for (c,i),p in blocks(rows)
                                if c not in (case,'E')) for a in arms])

if __name__=='__main__':
    diagnostics(load_scores(read_answers(),base/'scores.csv'))
