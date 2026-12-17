"""Audit the stored verification summaries; --full repeats all finite cases."""
from collections import Counter,defaultdict
from pathlib import Path
import json
import sys
import worker
import verify_reserve
import make_cases

here=Path(__file__).resolve().parent
def data(filename):
    return json.loads((here/filename).read_text())

def review(manifest,result,expected,engine,full):
    specs=data(manifest)['items']
    assert expected==specs
    rows=data(result)
    assert len(rows)==len(specs)
    assert [r['spec'] for r in rows]==specs
    table=defaultdict(Counter)
    for x in rows:
        s,v=x['spec'],x['stats']
        if full:
            assert engine(s)==v,s
        if s['kind']=='ring':
            assert v['target'] in v['spectrum']
            assert v['required_pins']==(s['k']+1)//2
        else:
            table[s['kind']].update(v)
    for key,counters in table.items():
        print(key,dict(counters))
    return table

def main(full):
    a=review('manifest.json','verified.json',list(make_cases.specs()),worker.run,full)
    assert a['all']['boards']==4+256+4**9
    t=sum(a.values(),Counter())
    assert t['boards']==544165==t['infeasible']+t['feasible']
    assert t['promise']==403714 and t['complete']==482952
    print('Combined parity table, excluding extra ring tests:',dict(t))
    b=review('reserve-manifest.json','reserve-final.json',list(verify_reserve.items()),
             verify_reserve.run,full)
    assert b['exhaustive']['graphs']==2*4**6 and not b['exhaustive']['partial']
    assert b['random']['graphs']==2160 and b['random']['partial']==489
    assert b['petals']['graphs']==15
    print('Replayed all finite jobs.' if full else 'Stored summary checks passed.')
if __name__=='__main__':
    main('--full' in sys.argv)
