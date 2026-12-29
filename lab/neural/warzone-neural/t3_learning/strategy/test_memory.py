"""Small deterministic checks of credit, persistence and observation context. No engine games."""
import json,unittest
from pathlib import Path
from bandit import select,utility,context,strategies,rank

class BanditTests(unittest.TestCase):
    def setUp(self):
        folder=Path(__file__).resolve().parents[3]/'t3-bot/strategy/game01'
        self.plan=json.loads((folder/'selection.json').read_text())['ranked'][0]['plan']
        model=json.loads((folder/'rbot3.js').read_text().split('=',1)[1].split(';\n',1)[0])
        self.families=model['strategy']['families']
        self.all=model['brain']['catalog']['families']
        self.enemy=[0.]*len(self.all)
        self.enemy[0]=1.
        self.scores=dict(kills=35,droidsLost=150,structureKills=0,structuresLost=10)

    def row(self,result):
        return dict(plan=self.plan,context=[0]*len(self.all),enemy=self.enemy,adherence=1.,
                outcome=result,score=self.scores,reward=utility(result,self.scores))

    def test_outcome_changes_selection(self):
        loss=select(self.families,self.all,[self.row(-1)])
        win=select(self.families,self.all,[self.row(1)])
        self.assertNotEqual(loss['ranked'][0]['plan']['mix'],self.plan['mix'])
        self.assertEqual(loss['alternative_plan'],win['ranked'][0]['plan'])
        self.assertEqual(win['ranked'][0]['plan'],self.plan)
        self.assertEqual(loss['without_update'],self.plan)
        self.assertEqual(loss['ranked'],select(self.families,self.all,json.loads(json.dumps([self.row(-1)])))['ranked'])

    def test_combinations(self):
        options=list(strategies(self.families))
        self.assertEqual(len(options),3*len(self.families)**2)
        for p in options:
            self.assertAlmostEqual(sum(p['mix'].values()),1)
            self.assertTrue(set(p['mix'])<=set(self.families))
        for a in self.families:
            for b in self.families:self.assertTrue(any(set(p['mix'])=={a,b} for p in options))

    def test_context_changes_estimate(self):
        r=self.row(-1);r['context']=self.enemy
        def score(v):
            return next(d['estimate'] for d in rank(self.families,self.all,[r],v)['ranked'] if d['plan']==self.plan)
        self.assertLess(score(self.enemy),score(self.enemy[::-1]))
        self.assertGreater(utility(1,self.scores),utility(0,self.scores))
        self.assertGreater(utility(0,self.scores),utility(-1,self.scores))
if __name__=='__main__':unittest.main()