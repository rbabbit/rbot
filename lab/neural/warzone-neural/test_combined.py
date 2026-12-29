"""Regression checks using the tested snapshot and actual local Warzone traces."""
import copy, json, subprocess, unittest, tempfile
from pathlib import Path
from unittest.mock import patch
import numpy as np
import torch
import train_combined as joint
import train_external as base
import multiplayer as mp
import version_manager as vm

class CombinedChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.version=next(r for r in vm.versions.catalog(vm.STORE) if r['name']=='GateHoldJoint2')
        cls.folder=vm.STORE/cls.version['id']
        entry=next(json.loads(x) for x in (base.ROOT/'external_bench.jsonl').read_text().splitlines()
                   if json.loads(x)['label']==cls.version['name'] and json.loads(x)['opponent']=='BFC')
        cls.job=Path(entry['job'])
        cls.rows=[json.loads(x[6:]) for x in (cls.job/'rbot3.0.log').read_text().splitlines() if x.startswith('WZMP1@')]
        cls.model=joint.load_model(cls.folder/'policy.zip')

    def test_deployed_script_and_observations(self):
        self.assertEqual((self.job/'bot.wz').read_bytes(),(self.folder/'bot.wz').read_bytes())
        script=(self.folder/'rbot3.js').read_text()
        self.assertNotIn('decision.json',script)
        code='const jointHeads='+json.dumps(joint.HEADS)+'; const neuralLayers = '+script.split('const neuralLayers = ')[1].split('function labTick(){')[0]
        code=code.replace('const mpCollect=true','const mpCollect=false')
        frames=[r['frame'] for r in self.rows]
        code+='\nconsole.log(JSON.stringify('+json.dumps(frames)+'.map(frozenCommand)));'
        js=json.loads(subprocess.run(['node'],input=code,text=True,capture_output=True,check=True).stdout)
        pred=self.model.predict(np.stack([joint.observe(f) for f in frames]),deterministic=True)[0]
        self.assertEqual(js,[joint.command(f,a.tolist()) for f,a in zip(frames,pred)])
        rows=copy.deepcopy(self.rows)
        mp.validate(rows,joint)
        with torch.no_grad():
            _,probs,_=self.model.policy.evaluate_actions(torch.tensor([x['obs'] for x in rows]),torch.tensor([x['action'] for x in rows]))
        torch.testing.assert_close(probs,torch.tensor([x['logp'] for x in rows]),atol=1.e-5,rtol=1.e-5)

    def test_separate_actor_outputs_and_boundaries(self):
        rows=copy.deepcopy(self.rows)
        mp.validate(rows,joint)
        model=joint.load_model(self.folder/'policy.zip')
        weights=model.policy.action_net.weight.detach().clone()
        base.update(model,rows,None,endings={60:-1.,len(rows)-1:1.})
        self.assertEqual(np.flatnonzero(model.rollout_buffer.episode_starts).tolist(),[0,61])
        delta=model.policy.action_net.weight.detach()-weights
        # Legacy games have movement receipts only. No economy samples should
        # train their output rows just because other sampled actions were used.
        credited=np.any([r['credit'] for r in rows],axis=0)
        self.assertTrue(credited[1])
        self.assertFalse(credited[3:12].any())
        self.assertEqual([bool(t.abs().max()>0) for t in delta.split(joint.HEADS)],credited.tolist())
        with self.assertRaisesRegex(ValueError,'Actor changed'):
            base.update(model,rows,-1.)
        self.assertEqual(base.actor_hash(self.model),base.actor_hash(joint.load_model(self.folder/'policy.zip')))

    def test_malformed_decisions(self):
        for fault in ('gap','role','command','frame'):
            rows=copy.deepcopy(self.rows)
            if fault=='gap':rows.pop(3)
            if fault=='role':rows[1]['roles']['main']+=1
            if fault=='command':rows[5]['action'][9]=2
            if fault=='frame':rows[5]['extra']=[];rows[5]['frame']['extra']=[0]
            with self.assertRaises((ValueError,IndexError)):mp.validate(rows,joint)

    def test_results(self):
        for us,other,score in [('contender','loser',1),('loser','contender',-1),('contender','contender',0)]:
            r=dict(seconds=1800,players=[dict(usertype=us),dict(usertype=other)])
            self.assertEqual(base.terminal_reward(r),score)
        with self.assertRaises(ValueError):base.terminal_reward(dict(r,seconds=12))

    def test_automatic_learning_filter(self):
        with tempfile.TemporaryDirectory() as temp,patch.object(mp,'CACHE',Path(temp)),patch.object(mp,'sync',return_value='Sync'),patch.object(mp,'learn',return_value='New') as train:
            k=self.version['id']
            mp.write(mp.CACHE/'remote.json',dict(selected=k))
            mp.write(mp.CACHE/'games.json',[dict(game=31,version=k),dict(game=32,version='other')])
            mp.automate(3)
            self.assertEqual(mp.cycle(),'Sync')
            train.assert_not_called()
            mp.automate(1)
            self.assertEqual(mp.cycle(),'New')
            train.assert_called_once_with(k,'MP-'+k[:6]+'-31')
            for v in (True,-1,2,'1'):
                with self.assertRaises(ValueError):mp.automate(v)

if __name__=='__main__':unittest.main()
