"""Offline checks only. Never launches Warzone or modifies production checkpoints."""
import json
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
import tempfile
import torch
from stable_baselines3 import PPO
import train_research as trainer
import dashboard
import worker
from types import SimpleNamespace

class InfrastructureTests(unittest.TestCase):
    def test_worker_repeats_and_stops(self):
        with tempfile.TemporaryDirectory() as tmp:
            calls = []
            def run(cmd, **kwargs):
                calls.append(cmd)
                if len(calls) == 2:
                    (Path(tmp) / "stop").touch()
                return SimpleNamespace(returncode=0)
            self.assertEqual(worker.run_loop(Path(tmp), run=run, pause=lambda _: None), 0)
            self.assertEqual(len(calls), 2)

    def test_worker_stops_on_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(worker.run_loop(Path(tmp), run=lambda *a, **k:
                             SimpleNamespace(returncode=1), pause=lambda _: None), 1)
    def test_checkpoint_and_update(self):
        model = PPO("MlpPolicy", trainer.Shape(), n_steps=128, batch_size=32,
                    n_epochs=1, policy_kwargs={"net_arch": [16, 16]}, seed=7)
        # Synthetic observations test the optimizer plumbing only.
        steps = [{"obs": [i / 128, 0.5, 0.2], "action": i % 2} for i in range(128)]
        before = [p.detach().clone() for p in model.policy.parameters()]
        trainer.update(model, steps, 1.0)
        self.assertTrue(any(not torch.equal(a, b) for a, b in zip(before, model.policy.parameters())))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.zip"
            model.save(path)
            self.assertEqual(PPO.load(path).num_timesteps, 128)

    def test_reject_short_rollout(self):
        with self.assertRaises(ValueError):
            trainer.update(None, [], 0)

    def test_dashboard_status(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), dashboard.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            request = urllib.request.Request(f"http://127.0.0.1:{server.server_port}/status")
            with urllib.request.urlopen(request) as response:
                self.assertIn("running", json.load(response))
        finally:
            server.shutdown()
            server.server_close()
            thread.join()

if __name__ == "__main__":
    torch.set_num_threads(1)
    unittest.main()
