import unittest
from check import blocks,read_plan,assess,overlap_average,make_prompt
from math import comb

class Portfolio(unittest.TestCase):
    def test_design(self):
        rows=read_plan()
        self.assertEqual(len({row['id'] for row in rows}),90)
        self.assertEqual(len(list(blocks(rows))),15)
        for case in 'ABCDE':
            self.assertEqual(len({r['sha256'] for r in rows if r['case']==case}),2)
            self.assertNotIn('严格',make_prompt(case,'6'))
    def test_dedup(self):
        p=[dict(family=1,target=1),dict(family=2,target=2)]
        self.assertEqual(assess(p,'target'),1)
        self.assertEqual(assess(p,'first'),1)
        self.assertEqual(assess(p,'both'),1)
        self.assertEqual(assess([dict(family=1,target=0),p[1]],'first'),0)
    def test_overlap(self):
        pool=list(blocks(read_plan()))[0][1]
        jobs=sum(pool.values(),[])
        for mask in range(64):
            for j,r in enumerate(jobs):
                r['target']=(mask>>j)&1
            avg=overlap_average(pool)
            a,b=[sum(r['target']==0 for r in jobs if r['arm']==g) for g in '56']
            self.assertAlmostEqual(avg['55'],1-comb(a,2)/3)
            self.assertAlmostEqual(avg['66'],1-comb(b,2)/3)
            self.assertAlmostEqual(avg['56'],1-a*b/9)
if __name__=='__main__':
    unittest.main()
