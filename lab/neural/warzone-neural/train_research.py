"""Research-order policy experiment with engine-recorded PPO rollouts."""
import json
import math
import re
import subprocess
import uuid
import zipfile
from pathlib import Path
import gymnasium as gym
import numpy as np
import torch
from stable_baselines3 import PPO
from stable_baselines3.common.logger import configure
import lab_options

ROOT = Path(__file__).resolve().parent
CHECKPOINT = ROOT / "research_policy.zip"
RUNNER = Path("C:/llama/install/wz/match.py")

class Shape(gym.Env):
    observation_space = gym.spaces.Box(0, 1, (3,), dtype=np.float32)
    action_space = gym.spaces.Discrete(2)
    def reset(self, *, seed=None, options=None):
        return np.zeros(3, dtype=np.float32), {}
    def step(self, action):
        raise RuntimeError("Use engine rollouts")

def wsl(path):
    p = path.resolve()
    return "/mnt/" + p.drive[0].lower() + "/" + p.as_posix()[3:]

def run_engine(job):
    proc = subprocess.run(["wsl.exe", "-d", "Ubuntu-24.04", "--exec", "/usr/bin/python3",
                           "-I", wsl(RUNNER), wsl(job)], capture_output=True, text=True, timeout=720)
    messages = []
    for line in proc.stdout.splitlines():
        try:
            value = json.loads(line)
            if isinstance(value, dict):
                messages.append(value)
        except ValueError:
            pass
    error = next((m['error'] for m in reversed(messages) if 'error' in m), None)
    replay = job / 'match.wzrp'
    if (proc.returncode or error or not any(m.get('complete') is True for m in messages)
            or not replay.is_file() or replay.stat().st_size < 100):
        raise RuntimeError('Match or replay failed: ' + str(error or proc.stderr[-300:] or job))
    return proc

def export(model):
    layers = []
    for layer in model.policy.mlp_extractor.policy_net:
        if isinstance(layer, torch.nn.Linear):
            layers.append(dict(weights=layer.weight.detach().tolist(), bias=layer.bias.detach().tolist()))
        elif isinstance(layer, torch.nn.Tanh):
            layers.append(dict(activation="tanh"))
        else:
            raise ValueError("Unsupported actor layer")
    head = model.policy.action_net
    layers.append(dict(weights=head.weight.detach().tolist(), bias=head.bias.detach().tolist()))
    return """const neuralLayers = """ + json.dumps(layers, separators=(",", ":")) + """;
function neuralLogits(input) {
 let x = input.slice();
 for (const l of neuralLayers) {
  if (l.activation) x = x.map(v => Math.tanh(v));
  else x = l.weights.map((r,i) => r.reduce((s,w,j) => s+w*x[j], l.bias[i]));
 }
 return x;
}
"""

def play(model):
    job = Path("C:/llama/wz-runs") / ("research-" + uuid.uuid4().hex)
    job.mkdir()
    prefix = export(model) + (ROOT / "neural_research.js").read_text(encoding="utf-8")
    with zipfile.ZipFile("C:/timerApp/BrutalRush/GateHold.zip") as src, zipfile.ZipFile(
            job / "bot.wz", "w", zipfile.ZIP_DEFLATED) as dst:
        for name in src.namelist():
            data = src.read(name)
            if name.endswith(".js"):
                text = data.decode("utf-8-sig")
                old = "const topics=early[i%5].concat(lane,rbLabs.flat());"
                if text.count(old) != 1:
                    raise ValueError("Unexpected controller version")
                text = text.replace(old, "const topics=neuralResearchOrder(early[i%5].concat(lane,rbLabs.flat()));")
                data = (prefix + "\n" + text).encode()
            dst.writestr(name, data)
    proc = run_engine(job)
    log = (job / "engine.log").read_text(encoding="utf-8", errors="replace")
    marker = "__REPORTextended__"
    if marker not in log:
        raise RuntimeError("No engine report: " + proc.stderr[-250:])
    report, _ = json.JSONDecoder().raw_decode(log.split(marker)[-1])
    if report["playerData"][0]["ai"]["scriptName"] != "LeftSweepReserve.js":
        raise ValueError("Unexpected controller")
    reward = {"winner": 1., "loser": -1., "draw": 0.}[report["playerData"][0]["usertype"]]
    steps = []
    for line in log.splitlines():
        if "NEURAL_STEP@" in line:
            row, _ = json.JSONDecoder().raw_decode(line.split("NEURAL_STEP@", 1)[1])
            steps.append(row)
    if len(steps) < 128:
        raise ValueError("Insufficient real policy decisions")
    return job, steps, reward

def update(model, steps, reward):
    if len(steps) < 128:
        raise ValueError("At least 128 recorded decisions are required")
    model.set_logger(configure(folder=None, format_strings=[]))
    # Train on the final rollout window, with the match result as terminal reward.
    # Actor is frozen throughout the match. Log probabilities are recomputed
    # under that same checkpoint before the PPO update.
    buf = model.rollout_buffer
    buf.reset()
    for i, row in enumerate(steps[-128:]):
        obs = np.asarray([row["obs"]], dtype=np.float32)
        action = torch.tensor([row["action"]], dtype=torch.long)
        with torch.no_grad():
            value, logp, _ = model.policy.evaluate_actions(torch.as_tensor(obs), action)
        buf.add(obs, np.array([[row["action"]]]), np.array([reward if i == 127 else 0.], dtype=np.float32),
                np.array([i == 0]), value, logp)
    buf.compute_returns_and_advantage(torch.zeros(1), np.array([True]))
    model.train()
    model.num_timesteps += 128

def save_checkpoint(model):
    temporary = ROOT / "research_policy_pending.zip"
    model.save(temporary)
    # Keep the last good checkpoint if writing fails.
    temporary.replace(CHECKPOINT)

if __name__ == "__main__":
    torch.set_num_threads(1)
    options = lab_options.from_environment()
    model = (PPO.load(CHECKPOINT, env=Shape(), **options) if CHECKPOINT.exists() else
             PPO("MlpPolicy", Shape(), n_steps=128, batch_size=32, **{**{'n_epochs': 2}, **options},
                 policy_kwargs={"net_arch": [16, 16]}, verbose=1, seed=42))
    if not CHECKPOINT.exists():
        save_checkpoint(model)
    job, steps, reward = play(model)
    update(model, steps, reward)
    save_checkpoint(model)
    with (ROOT / "research_results.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(dict(job=str(job), decisions=len(steps), reward=reward)) + "\n")
    print("Updated PPO from", len(steps), "live decisions. Reward", reward, "Job", job, flush=True)
