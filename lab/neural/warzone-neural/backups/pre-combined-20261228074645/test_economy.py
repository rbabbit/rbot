"""Offline checks for the separate economy controller and actor export."""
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
import train_economy as economy
import train_research as shared


class EconomyTests(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        self.model = PPO("MlpPolicy", shared.Shape(), n_steps=128, batch_size=32,
                         policy_kwargs={"net_arch": [16, 16]}, seed=17)

    def test_controller_only_changes_research_scheduler(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bot.wz"
            economy.make_controller(self.model, path)
            with zipfile.ZipFile(path) as z:
                script = z.read("multiplay/skirmish/LeftSweepReserve.js").decode()
            self.assertEqual(script.count("if(!neuralAllowResearch())continue;"), 1)
            self.assertIn('setTimer("rbAdvance",500)', script)

    @unittest.skipUnless(shutil.which("node"), "Node is needed for JS parity check")
    def test_export_matches_pytorch(self):
        obs = np.array([0.3, 0.5, 0.2], dtype=np.float32)
        with torch.no_grad():
            features = self.model.policy.mlp_extractor.forward_actor(torch.as_tensor(obs))
            expected = self.model.policy.action_net(features).numpy()
        js = shared.export(self.model) + "\nconsole.log(JSON.stringify(neuralLogits([0.3,0.5,0.2])));"
        actual = json.loads(subprocess.check_output(["node", "-e", js], text=True))
        np.testing.assert_allclose(actual, expected, atol=1e-6)


if __name__ == "__main__":
    unittest.main()
