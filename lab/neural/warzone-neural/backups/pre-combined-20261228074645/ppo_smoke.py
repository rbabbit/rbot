"""Synthetic PPO plumbing check. This is not a Warzone environment."""
from pathlib import Path
import gymnasium as gym
from gymnasium import spaces
import numpy as np
import torch
from stable_baselines3 import PPO

class SmokeEnv(gym.Env):
    def __init__(self):
        self.observation_space = spaces.Box(-1, 1, (4,), dtype=np.float32)
        self.action_space = spaces.Discrete(2)
        self.steps = 0

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        self.steps = 0
        self.state = self.np_random.uniform(-1, 1, 4).astype(np.float32)
        return self.state.copy(), {}

    def step(self, action):
        reward = float(int(action) == int(self.state[0] > 0))
        self.steps += 1
        self.state = self.np_random.uniform(-1, 1, 4).astype(np.float32)
        return self.state.copy(), reward, self.steps >= 16, False, {}

if __name__ == "__main__":
    torch.set_num_threads(1)
    folder = Path(__file__).parent
    model = PPO("MlpPolicy", SmokeEnv(), n_steps=128, batch_size=32,
                policy_kwargs={"net_arch": [32, 32]}, seed=42, verbose=0)
    before = [p.detach().clone() for p in model.policy.parameters()]
    model.learn(total_timesteps=1024)
    delta = sum(float((p.detach()-old).abs().sum()) for p, old in zip(model.policy.parameters(), before))
    assert delta > 0
    model.save(str(folder / "smoke_checkpoint"))
    loaded = PPO.load(str(folder / "smoke_checkpoint"), env=SmokeEnv())
    print(f"PPO synthetic check: {loaded.num_timesteps} steps, weight change {delta:.4f}")
