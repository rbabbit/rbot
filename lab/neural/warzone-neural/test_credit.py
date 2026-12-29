"""Regression tests with real logged states. No engine launches or network activity."""
import copy,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import torch
import train_combined as agent
import train_external as trainer
import multiplayer as mp
import compare,credit
import version_manager as vm

class AppliedCredit(unittest.TestCase):
    def test_held_advance_credit(self):
        rows=[]
        for _ in range(2):
            for i in range(6):
                rows.append(dict(used=0 if i==0 else 7|1<<14,routeSeq=1,
                    frame=dict(seq=i+1,feedback=dict(v=2,seq=i,plan=int(i>0),
                        mask=0 if i<2 else 7|1<<14))))
        mask=credit.masks(rows,{5:-1,11:1})
        self.assertEqual(mask[:,:3].all(1).tolist(),[True,False,False,False,False,False]*2)
        self.assertEqual(mask[:,14].tolist(),[False,True,True,True,True,True]*2)
        rows[-2]['routeSeq']=5
        with self.assertRaises(ValueError):credit.masks(rows,{5:-1,11:1})
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.game=mp.read(mp.CACHE/'713.json')
        cls.parent=cls.game['version']
        cls.root=vm.STORE/cls.parent
        cls.rows=cls.game['rows']

    def test_unused_route_samples_cannot_change_weights(self):
        def replay(change):
            model=agent.load_model(self.root/'policy.zip')
            rows=copy.deepcopy(self.rows)
            if change:
                for i,r in enumerate(rows):
                    if i%3:
                        for k in range(3):r['action'][k]=(r['action'][k]+1)%agent.HEADS[k]
                        r['target']=agent.command(r['frame'],r['action'])['target']
            mp.validate(rows,agent)
            with torch.no_grad():
                p=model.policy.evaluate_actions(torch.tensor([r['obs'] for r in rows]),torch.tensor([r['action'] for r in rows]))[1]
                for r,lp in zip(rows,p):r['logp']=lp.item()
            torch.manual_seed(713)
            trainer.update(model,rows,1)
            for i,r in enumerate(rows):
                if i%3:self.assertFalse(any(r['credit'][:3]))
                if i%3==0 and r['actual']!=r['target']:self.assertFalse(r['credit'][1])
            return trainer.actor_hash(model)
        self.assertEqual(replay(False),replay(True))

    def test_held_plan_credit_and_episode_boundaries(self):
        rows=[]
        for _ in range(2):
            for i in range(3):
                rows.append(dict(used=2,frame=dict(seq=i+1,feedback=dict(v=2,seq=i,
                    plan=1 if i else 0,mask=2+(8+128 if i==2 else 0)))))
        mask=credit.masks(rows,{2:1,5:-1})
        self.assertEqual(mask[:,3].tolist(),[True,False,False]*2)
        self.assertTrue(mask[:,1].all())
        self.assertFalse(mask[:,0].any())
        rows[-1]['frame']['feedback']['plan']=0
        with self.assertRaises(ValueError):credit.masks(rows,{2:1,5:-1})

    def test_cumulative_same_parent(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(mp,'CACHE',Path(tmp)), \
                patch.object(mp,'train',return_value={}) as train,patch.object(vm,'create',return_value='Created'):
            g=copy.deepcopy(self.game)
            metadata=[]
            for i in (1,2,3):
                g['game']=i
                if i==3:g['version']='unrelated'
                metadata.append({k:g[k] for k in ('version','reward','game','closed')})
                mp.write(mp.CACHE/f'{i}.json',g)
            mp.write(mp.CACHE/'games.json',metadata+[metadata[0]])
            with patch.object(mp,'recordings',return_value={self.parent:{},'first':{'games':[1]}}):
                mp.learn(self.parent,'TestCreditPooled')
            self.assertEqual([g['game'] for g in train.call_args.args[1]],[1,2])

    def test_benchmark_retention(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(compare,'REPORTS',Path(tmp)):
            report=dict(state='finished',rival='All',parent='p',id='batch',versions=[
                dict(id='p',name='old'),dict(id='c',name='new')],trials=[
                dict(side=i%2,outcome='timeout') for i in range(6)])
            compare.retain(report)
            self.assertEqual(report['retained'],'old')
            report['trials'][1]['outcome']='winner'
            compare.retain(report)
            self.assertEqual(report['retained'],'new')
            self.assertEqual(compare.status()['retained']['p']['id'],'c')

    def test_outcomes_dominate_shaping(self):
        f=dict(extra=[0]*12,units=10,deaths=0,buildings=10)
        rows=[dict(frame=dict(f,feedback=dict(casualties=i*100,factoriesLost=i,escaped=i))) for i in range(12)]
        credit.rewards(rows,{11:-1})
        self.assertLessEqual(sum(r['reward'] for r in rows),-.49)
        self.assertGreater(rows[0]['signals']['escape'],0)
        self.assertEqual(rows[-1]['signals']['buildings'],0)
