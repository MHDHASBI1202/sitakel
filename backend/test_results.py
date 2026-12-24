import json
import unittest
from unittest.mock import patch
from backend import results

items = [dict(levels=[dict(requires_link=True)] * 5) for _ in range(11)]


def sample(levels, login="opd", **overrides):
    data = [dict(level=str(n), checked='yes', link='https://example.org') for n in levels]
    data[0].update(overrides)
    return dict(answers=json.dumps(data), status='Terverifikasi', org=login, login=login)


class MaturityTest(unittest.TestCase):
    def test_every_score(self):
        for i, name in enumerate(results.LABELS):
            for total in range(11+i*9, 20+i*9):
                with self.subTest(total=total):
                    n, extra = divmod(total, 11)
                    result = results.individual(sample([n+1]*extra+[n]*(11-extra)), items)
                    self.assertEqual((result['score'],result['category'],result['stage']), (total,name,n))

    def test_lowest(self):
        value = results.individual(sample([5]*10+[1]), items)
        self.assertEqual((value['score'], value['stage'], value['lowest']), (51,1,[11]))
        self.assertTrue(value['limited'])

    def test_incomplete(self):
        for row in [sample([3]*10),sample([2]*12),sample([0]*11),sample([6]*11),
                    sample([3]*11,link=''),sample([3]*11,checked='no'),sample([3]*11,correction='x'),
                    {**sample([2]*11),'status':'Menunggu verifikasi'}]:
            report=results.calculate([row,sample([5]*11,'other')],2026,items)
            self.assertIsNone(report['aggregate'])
            self.assertFalse(report['scores'])
            self.assertIsNone(report['progress'][0]['result'])

    def test_ranking_and_integrity(self):
        rows=[sample([n]*11,k) for n,k in zip([4,4,3],'abc')]
        for ties,last in [('dense',2),('competition',3)]:
            policy=dict(approval='TEST',year=2026,version=results.VERSION,ranking='score_desc',
                        participants=list('abc'),ties=ties,instrument=results.digest(items))
            with patch.object(results,'RULES') as path:
                path.read_text.return_value=json.dumps(policy)
                r=results.calculate(rows,2026,items)
                self.assertEqual([s['rank'] for s in r['scores']], [1,1,last])
                self.assertEqual(r['aggregate']['average'],'40.33')
                self.assertFalse(results.calculate(rows,2027,items)['signature'])
                self.assertFalse(results.calculate(rows[:2],2026,items)['signature'])
                self.assertNotEqual(r['signature'],results.calculate(rows[:2]+[sample([1]*11,'c')],2026,items)['signature'])

