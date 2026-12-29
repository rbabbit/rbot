"""Recover the frozen actor embedded in an experimental match archive."""
import json
import sys
import zipfile
from pathlib import Path
import torch
from stable_baselines3 import PPO
from train_research import ROOT, Shape, update, CHECKPOINT

job = Path(sys.argv[1])
with zipfile.ZipFile(job / "bot.wz") as z:
    name = next(n for n in z.namelist() if n.endswith(".js"))
    source = z.read(name).decode()
layers, _ = json.JSONDecoder().raw_decode(source.split("const neuralLayers = ", 1)[1])
model = PPO("MlpPolicy", Shape(), n_steps=128, batch_size=32, n_epochs=2,
            policy_kwargs={"net_arch": [16, 16]}, seed=42)
modules = [m for m in model.policy.mlp_extractor.policy_net if isinstance(m, torch.nn.Linear)]
modules.append(model.policy.action_net)
arrays = [l for l in layers if "weights" in l]
assert len(modules) == len(arrays)
with torch.no_grad():
    for module, layer in zip(modules, arrays):
        module.weight.copy_(torch.tensor(layer["weights"]))
        module.bias.copy_(torch.tensor(layer["bias"]))
log = (job / "engine.log").read_text(encoding="utf-8", errors="replace")
report, _ = json.JSONDecoder().raw_decode(log.split("__REPORTextended__")[-1])
reward = {"winner": 1., "loser": -1., "draw": 0.}[report["playerData"][0]["usertype"]]
steps = [json.JSONDecoder().raw_decode(line.split("NEURAL_STEP@", 1)[1])[0]
         for line in log.splitlines() if "NEURAL_STEP@" in line]
assert len(steps) >= 128
before = [p.detach().clone() for p in model.policy.parameters()]
update(model, steps, reward)
delta = sum(float((p.detach()-q).abs().sum()) for p,q in zip(model.policy.parameters(), before))
assert delta > 0
model.save(CHECKPOINT)
print("Real decisions", len(steps), "reward", reward, "weight change", delta)
