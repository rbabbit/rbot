import json
import shutil
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path

import numpy as np
import torch
from stable_baselines3 import PPO

import train_navigation as nav
import train_research as shared


class NavigationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.model = PPO('MlpPolicy', nav.Shape(), n_steps=nav.ROLLOUT, batch_size=16,
                        policy_kwargs={'net_arch': [16, 16]}, seed=109)

    def test_controller(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'bot.wz'
            nav.make_controller(self.model, path)
            with zipfile.ZipFile(path) as z:
                script = z.read('multiplay/skirmish/LeftSweepReserve.js').decode()
            self.assertIn('if(kind===DORDER_MOVE){navIssue(d,step,p);return;}', script)
            self.assertIn('NAV_ORDER@', script)
            if shutil.which('node'):
                subprocess.run(['node', '--check'], input=script, text=True, check=True, capture_output=True)

    @unittest.skipUnless(shutil.which('node'), 'Node is required')
    def test_actor_and_actual_order(self):
        obs = np.linspace(0, 1, nav.OBSERVATIONS, dtype=np.float32)
        with torch.no_grad():
            expected = self.model.policy.action_net(
                self.model.policy.mlp_extractor.forward_actor(torch.as_tensor(obs))).numpy()
        code = shared.export(self.model) + '\nconsole.log(JSON.stringify(neuralLogits(' + json.dumps(obs.tolist()) + ')));'
        actual = json.loads(subprocess.check_output(['node', '-e', code], text=True))
        np.testing.assert_allclose(actual, expected, atol=1e-6)
        source = (nav.ROOT / 'neural_navigation.js').read_text(encoding='utf-8')
        stub = """
        const me=0, mapWidth=100, mapHeight=100, gameTime=8000, uy=1, DORDER_MOVE=1, RESEARCH_LAB=2;
        const home={x:10,y:10}, goal={x:90,y:90}, orders={};
        const distance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
        const rbY=y=>y, guns=()=>true, getDroidLimit=()=>150, playerPower=()=>500;
        const unit={id:4,x:20,y:20,order:0}, enumDroid=()=>[unit], enumStruct=()=>[];
        let issued=null;
        const droidCanReach=()=>true, orderDroidLoc=(d,k,x,y)=>(issued={id:d.id,k,x,y},true);
        const debug=()=>{};
        const neuralLogits=()=>[100,-100,-100,100,-100,-100,-100,-100,100,100,-100,-100];
        """
        code = stub + source + """
        navIssue(unit,'rally',{x:10,y:30});
        const rally=issued;
        navIssue(unit,'gate',{x:40,y:60});
        console.log(JSON.stringify({rally,route:issued}));
        """
        result = json.loads(subprocess.check_output(['node', '-e', code], text=True))
        self.assertEqual(result['rally'], dict(id=4, k=1, x=6, y=28))
        self.assertEqual(result['route'], dict(id=4, k=1, x=34, y=40))

    def test_ppo_update(self):
        rows = [dict(obs=[0.5] * nav.OBSERVATIONS, action=[0, 1, 2, 0])
                for _ in range(nav.ROLLOUT)]
        nav.update(self.model, rows, -1.)
        self.assertEqual(self.model.num_timesteps, nav.ROLLOUT)


if __name__ == '__main__':
    unittest.main()
