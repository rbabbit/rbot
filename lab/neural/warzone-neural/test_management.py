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

import train_management as management
import train_research as shared


class ManagementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.model = PPO('MlpPolicy', management.Shape(), n_steps=128, batch_size=32,
                        policy_kwargs={'net_arch': [16, 16]}, seed=83)

    def test_controller_hooks(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'bot.wz'
            management.make_controller(self.model, path)
            with zipfile.ZipFile(path) as z:
                script = z.read('multiplay/skirmish/LeftSweepReserve.js').decode()
            for hook in ('MANAGE_STEP@', 'managementInfrastructure(idle,spend)',
                         'managementPlan()[1]', 'managementPlan()[3]',
                         'managementPlan()[4]', 'managementPlan()[5]', 'managementPlan()[6]'):
                self.assertIn(hook, script)
            if shutil.which('node'):
                subprocess.run(['node', '--check'], input=script, text=True, check=True, capture_output=True)

    @unittest.skipUnless(shutil.which('node'), 'Node required for actor parity')
    def test_export_parity(self):
        obs = np.linspace(0, 1, management.OBSERVATIONS, dtype=np.float32)
        with torch.no_grad():
            features = self.model.policy.mlp_extractor.forward_actor(torch.as_tensor(obs))
            expected = self.model.policy.action_net(features).numpy()
        js = shared.export(self.model) + '\\nconsole.log(JSON.stringify(neuralLogits(' + json.dumps(obs.tolist()) + ')));'
        js = js.replace('\\n', '\n')
        actual = json.loads(subprocess.check_output(['node', '-e', js], text=True))
        np.testing.assert_allclose(actual, expected, atol=1e-6)

    def test_update_from_sampled_actions(self):
        rows = [dict(obs=[0.5] * management.OBSERVATIONS, action=[0] * len(management.HEADS))
                for _ in range(128)]
        management.update(self.model, rows, 1.0)
        self.assertEqual(self.model.num_timesteps, 128)


if __name__ == '__main__':
    unittest.main()
