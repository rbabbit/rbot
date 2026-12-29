import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

import torch

import lab_status
import train_cannon as cannon
import train_navigation as navigation
import version_manager


class CannonProfileTests(unittest.TestCase):
    def test_frozen_seed_and_separate_checkpoint(self):
        torch.set_num_threads(1)
        seed = cannon.SEED / 'policy.zip'
        original = hashlib.sha256(seed.read_bytes()).hexdigest()
        with tempfile.TemporaryDirectory() as folder:
            checkpoint = Path(folder) / 'cannon_policy.zip'
            with patch.object(cannon, 'CHECKPOINT', checkpoint):
                model = cannon.load_model()
                self.assertEqual(model.num_timesteps, 96)
                rows = [dict(obs=[0.5] * navigation.OBSERVATIONS, action=[0, 1, 2, 0])
                        for _ in range(navigation.ROLLOUT)]
                navigation.update(model, rows, 1.0)
                model.save(checkpoint)
                self.assertEqual(cannon.load_model().num_timesteps, 96 + navigation.ROLLOUT)
                cannon.make_controller(model, Path(folder) / 'bot.wz')
                with zipfile.ZipFile(Path(folder) / 'bot.wz') as bot:
                    self.assertIn(b'NAV_STEP@', bot.read('multiplay/skirmish/LeftSweepReserve.js'))
                store = Path(folder) / 'versions'
                with patch.object(version_manager, 'STORE', store):
                    self.assertEqual(version_manager.create('CannonTest', 'cannon'), 'Created CannonTest')
                    manifest = next(store.glob('*/manifest.json'))
                    self.assertEqual(json.loads(manifest.read_text())['mode'], 'cannon')
        self.assertEqual(hashlib.sha256(seed.read_bytes()).hexdigest(), original)

    def test_history_and_export_mode(self):
        job = lab_status.RUNS / ('cannon-' + 'a' * 32)
        self.assertEqual(lab_status.safe_job(str(job)), job)
        self.assertIn('cannon', lab_status.MODES)


if __name__ == '__main__':
    unittest.main()
