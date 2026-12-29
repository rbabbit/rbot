"""PPO training for the separate infrastructure and planning policy."""
import json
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
import train_research as shared

ROOT = Path(__file__).resolve().parent
CHECKPOINT = ROOT / 'management_policy.zip'
HEADS = (3, 2, 2, 2, 2, 2, 2)
OBSERVATIONS = 11


class Shape(gym.Env):
    observation_space = gym.spaces.Box(0, 1, (OBSERVATIONS,), dtype=np.float32)
    action_space = gym.spaces.MultiDiscrete(HEADS)

    def reset(self, *, seed=None, options=None):
        return np.zeros(OBSERVATIONS, dtype=np.float32), {}

    def step(self, action):
        raise RuntimeError('Use engine rollouts')


def make_controller(model, destination):
    prefix = shared.export(model) + (ROOT / 'neural_management.js').read_text(encoding='utf-8')
    with zipfile.ZipFile('C:/timerApp/BrutalRush/GateHold.zip') as src, zipfile.ZipFile(
            destination, 'w', zipfile.ZIP_DEFLATED) as dst:
        for name in src.namelist():
            data = src.read(name)
            if name == 'multiplay/skirmish/LeftSweepReserve.js':
                script = data.decode('utf-8-sig')
                changes = [
                    ('const topics=early[i%5].concat(lane,rbLabs.flat());',
                     'if(!managementPlan()[1])continue;\n  const topics=managementTopics(i,early,lane,rbLabs);'),
                    ('const idleC=camps.filter(structureIdle);',
                     'if(!managementPlan()[4])return;\n const idleC=camps.filter(structureIdle);'),
                    ('for(const s of hurt){', 'for(const s of hurt){\n    if(managementPlan()[5]&&s.health>=50)continue;'),
                    ('const front=rbFront.filter(', 'managementInfrastructure(idle,spend);\n const front=rbFront.filter('),
                    ('const plan=front.concat(rbBack).filter(p=>!exposed(p));',
                     'const plan=(managementPlan()[3]?front.concat(rbBack):[]).filter(p=>!exposed(p));'),
                    ('const pool=frontGates.length?frontGates:allowed.filter(j=>j.kind===gateType);',
                     'const other=allowed.filter(j=>j.kind===gateType&&rbY(j.y)===37);\n'
                     '  const preferred=managementPlan()[6]?other:frontGates;\n'
                     '  const pool=preferred.length?preferred:allowed.filter(j=>j.kind===gateType);'),
                ]
                for before, after in changes:
                    if script.count(before) != 1:
                        raise ValueError('Unexpected controller section: ' + before)
                    script = script.replace(before, after, 1)
                data = (prefix + '\n' + script).encode('utf-8')
            dst.writestr(name, data)


def play(model):
    job = Path('C:/llama/wz-runs') / ('management-' + uuid.uuid4().hex)
    job.mkdir()
    make_controller(model, job / 'bot.wz')
    proc = shared.run_engine(job)
    log = (job / 'engine.log').read_text(encoding='utf-8', errors='replace')
    marker = '__REPORTextended__'
    if marker not in log:
        raise RuntimeError('No engine report: ' + proc.stderr[-250:])
    report, _ = json.JSONDecoder().raw_decode(log.split(marker)[-1])
    player = report['playerData'][0]
    if player.get('ai', {}).get('scriptName') != 'LeftSweepReserve.js':
        raise ValueError('Unexpected controller')
    reward = {'winner': 1., 'loser': -1., 'draw': 0.}[player['usertype']]
    steps = []
    for line in log.splitlines():
        if 'MANAGE_STEP@' in line:
            row, _ = json.JSONDecoder().raw_decode(line.split('MANAGE_STEP@', 1)[1])
            if (len(row['obs']) != OBSERVATIONS or len(row['action']) != len(HEADS)
                    or any(type(a) is not int or not 0 <= a < n for a, n in zip(row['action'], HEADS))
                    or not all(0 <= x <= 1 for x in row['obs'])):
                raise ValueError('Invalid management observation or action')
            steps.append(row)
    if len(steps) < 128:
        raise ValueError(f'Insufficient live decisions: {len(steps)}; engine log: {job}')
    return job, steps, reward


def update(model, steps, reward):
    if len(steps) < 128:
        raise ValueError('At least 128 recorded decisions are required')
    model.set_logger(configure(folder=None, format_strings=[]))
    buf = model.rollout_buffer
    buf.reset()
    for i, row in enumerate(steps[-128:]):
        obs = np.asarray([row['obs']], dtype=np.float32)
        actions = np.asarray([row['action']], dtype=np.int64)
        with torch.no_grad():
            value, logp, _ = model.policy.evaluate_actions(torch.as_tensor(obs), torch.as_tensor(actions))
        buf.add(obs, actions, np.array([reward if i == 127 else 0.], dtype=np.float32),
                np.array([i == 0]), value, logp)
    buf.compute_returns_and_advantage(torch.zeros(1), np.array([True]))
    model.train()
    model.num_timesteps += 128


def load_model():
    options = lab_options.from_environment()
    return (PPO.load(CHECKPOINT, env=Shape(), **options) if CHECKPOINT.exists() else
            PPO('MlpPolicy', Shape(), n_steps=128, batch_size=32,
                **{**{'n_epochs': 2}, **options}, policy_kwargs={'net_arch': [16, 16]}, seed=83))


def save(model):
    pending = ROOT / 'management_policy_pending.zip'
    model.save(pending)
    pending.replace(CHECKPOINT)


if __name__ == '__main__':
    torch.set_num_threads(1)
    model = load_model()
    if not CHECKPOINT.exists():
        save(model)
    before = [p.detach().clone() for p in model.policy.parameters()]
    job, steps, reward = play(model)
    update(model, steps, reward)
    changed = any(not torch.equal(a, b) for a, b in zip(before, model.policy.parameters()))
    save(model)
    result = dict(job=str(job), decisions=len(steps), reward=reward, weights_changed=changed,
                  timesteps=model.num_timesteps,
                  actions=[{str(a): sum(s['action'][i] == a for s in steps) for a in range(n)}
                           for i, n in enumerate(HEADS)])
    with (ROOT / 'management_results.jsonl').open('a', encoding='utf-8') as f:
        f.write(json.dumps(result) + '\n')
    print(json.dumps(result), flush=True)
