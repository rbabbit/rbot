"""PPO over episode-level bot selection using actual headless matches."""
import json
import re
import subprocess
import sys
import uuid
from pathlib import Path

import gymnasium as gym
import numpy as np
import torch
from stable_baselines3 import PPO

ROOT = Path(__file__).resolve().parent
RUNS = ROOT / "runs"
RUNNER = Path("C:/llama/install/wz/match.py")
BOT_FILES = [Path("C:/timerApp/BrutalRush/GateHold.zip"),
             Path("C:/timerApp/BrutalRush/TwinGate.zip")]

def wsl_path(path):
    p = path.resolve()
    return "/mnt/" + p.drive[0].lower() + "/" + p.as_posix()[3:]

class Matches(gym.Env):
    def __init__(self):
        self.observation_space = gym.spaces.Box(0, 1, (3,), dtype=np.float32)
        self.action_space = gym.spaces.Discrete(len(BOT_FILES))
        self.last = np.array([0.5, 0.5, 0.0], dtype=np.float32)

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        return self.last.copy(), {}

    def step(self, action):
        if (ROOT / "stop").exists():
            raise RuntimeError("Training stopped by controller.")
        index = int(action)
        job = RUNS / uuid.uuid4().hex
        job.mkdir(parents=True)
        (job / "bot.wz").write_bytes(BOT_FILES[index].read_bytes())
        # The existing isolated runner restricts jobs to llama/wz-runs.
        job = Path("C:/llama/wz-runs") / ("neural-" + job.name)
        job.mkdir()
        src = RUNS / job.name.removeprefix("neural-")
        (job / "bot.wz").write_bytes((src / "bot.wz").read_bytes())
        from train_research import run_engine
        result = run_engine(job)
        log = (job / "engine.log").read_text(encoding="utf-8", errors="replace")
        marker = "__REPORTextended__"
        if marker not in log:
            raise RuntimeError("Engine did not produce a match report. " + result.stderr[-300:])
        report, _ = json.JSONDecoder().raw_decode(log.split(marker)[-1])
        player = report["playerData"][0]
        if player["usertype"] not in ("winner", "loser", "draw"):
            raise RuntimeError("Unrecognized match result")
        reward = {"winner": 1., "loser": -1., "draw": 0.}[player["usertype"]]
        self.last = np.array([(reward + 1) / 2, index / max(1, len(BOT_FILES)-1),
                              min(1, report["gameTime"] / 1800000)], dtype=np.float32)
        with (ROOT / "results.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps({"job": str(job), "bot": BOT_FILES[index].name,
                                "result": player["usertype"], "reward": reward}) + "\n")
        # One episode is one match. Preserve previous match context on reset.
        return self.last.copy(), reward, True, False, {}

if __name__ == "__main__":
    torch.set_num_threads(1)
    env = Matches()
    checkpoint = ROOT / "match_policy.zip"
    model = (PPO.load(checkpoint, env=env) if checkpoint.exists() else
             PPO("MlpPolicy", env, n_steps=2, batch_size=2, n_epochs=2,
                 policy_kwargs={"net_arch": [16, 16]}, verbose=1))
    model.learn(total_timesteps=2, reset_num_timesteps=False)
    model.save(checkpoint)
