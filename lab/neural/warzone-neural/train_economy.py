"""Train a separate PPO policy on live research-spending decisions."""
import json
import subprocess
import uuid
import zipfile
from pathlib import Path

import torch
from stable_baselines3 import PPO
import train_research as shared
import lab_options

ROOT = Path(__file__).resolve().parent
CHECKPOINT = ROOT / "economy_policy.zip"


def make_controller(model, destination):
    prefix = shared.export(model) + (ROOT / "neural_economy.js").read_text(encoding="utf-8")
    with zipfile.ZipFile("C:/timerApp/BrutalRush/GateHold.zip") as src, zipfile.ZipFile(
            destination, "w", zipfile.ZIP_DEFLATED) as dst:
        for name in src.namelist():
            data = src.read(name)
            if name == "multiplay/skirmish/LeftSweepReserve.js":
                text = data.decode("utf-8-sig")
                anchor = "if(!structureIdle(l)||money<80)continue;"
                if text.count(anchor) != 1:
                    raise ValueError("Unexpected research scheduler")
                text = text.replace(anchor, anchor + "\n  if(!neuralAllowResearch())continue;")
                data = (prefix + "\n" + text).encode("utf-8")
            dst.writestr(name, data)


def play(model):
    job = Path("C:/llama/wz-runs") / ("economy-" + uuid.uuid4().hex)
    job.mkdir()
    make_controller(model, job / "bot.wz")
    proc = shared.run_engine(job)
    log = (job / "engine.log").read_text(encoding="utf-8", errors="replace")
    marker = "__REPORTextended__"
    if marker not in log:
        raise RuntimeError("No engine report: " + proc.stderr[-250:])
    report, _ = json.JSONDecoder().raw_decode(log.split(marker)[-1])
    player = report["playerData"][0]
    if player["ai"]["scriptName"] != "LeftSweepReserve.js":
        raise ValueError("Unexpected controller")
    reward = {"winner": 1., "loser": -1., "draw": 0.}[player["usertype"]]
    steps = []
    for line in log.splitlines():
        if "ECON_STEP@" in line:
            row, _ = json.JSONDecoder().raw_decode(line.split("ECON_STEP@", 1)[1])
            steps.append(row)
    if len(steps) < 128:
        raise ValueError(f"Insufficient live decisions: {len(steps)}; engine log: {job}")
    return job, steps, reward


def save(model):
    pending = ROOT / "economy_policy_pending.zip"
    model.save(pending)
    pending.replace(CHECKPOINT)


if __name__ == "__main__":
    torch.set_num_threads(1)
    options = lab_options.from_environment()
    model = (PPO.load(CHECKPOINT, env=shared.Shape(), **options) if CHECKPOINT.exists() else
             PPO("MlpPolicy", shared.Shape(), n_steps=128, batch_size=32, **{**{'n_epochs': 2}, **options},
                 policy_kwargs={"net_arch": [16, 16]}, seed=17))
    if not CHECKPOINT.exists():
        save(model)
    before = [p.detach().clone() for p in model.policy.parameters()]
    job, steps, reward = play(model)
    shared.update(model, steps, reward)
    changed = any(not torch.equal(a, b) for a, b in zip(before, model.policy.parameters()))
    save(model)
    result = dict(job=str(job), decisions=len(steps), actions={str(a): sum(s["action"] == a for s in steps)
                  for a in (0, 1)}, reward=reward, weights_changed=changed,
                  timesteps=model.num_timesteps)
    with (ROOT / "economy_results.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(result) + "\n")
    print(json.dumps(result), flush=True)
