"""Train a separate spatial staging policy on recorded engine decisions."""
import json
import hashlib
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
CHECKPOINT = ROOT / 'navigation_policy.zip'
HEADS = (3, 3, 3, 3)
OBSERVATIONS = 14
ROLLOUT = 32


class Shape(gym.Env):
    observation_space = gym.spaces.Box(0, 1, (OBSERVATIONS,), dtype=np.float32)
    action_space = gym.spaces.MultiDiscrete(HEADS)

    def reset(self, *, seed=None, options=None):
        return np.zeros(OBSERVATIONS, dtype=np.float32), {}

    def step(self, action):
        raise RuntimeError('Use recorded engine rollouts')


def make_controller(model, destination):
    prefix = shared.export(model) + (ROOT / 'neural_navigation.js').read_text(encoding='utf-8')
    with zipfile.ZipFile('C:/timerApp/BrutalRush/GateHold.zip') as src, zipfile.ZipFile(
            destination, 'w', zipfile.ZIP_DEFLATED) as dst:
        for name in src.namelist():
            data = src.read(name)
            if name == 'multiplay/skirmish/LeftSweepReserve.js':
                if hashlib.sha256(data).hexdigest() != '810e8d3ad22d53469d6301a45d22f3f50eed0079505c7a88c55195b7e9c2b2f3':
                    raise ValueError('The saved flamer+cannon source has changed')
                script = data.decode('utf-8-sig')
                hook = 'function issue(d,step,p,kind=DORDER_MOVE){'
                if script.count(hook) != 1:
                    raise ValueError('Unexpected movement handoff')
                script = script.replace(hook, hook + '\n  if(kind===DORDER_MOVE){navIssue(d,step,p);return;}', 1)
                construction = 'const front=rbFront.filter('
                if script.count(construction) != 1:
                    raise ValueError('Unexpected construction handoff')
                script = script.replace(construction, 'navInfrastructure(idle,spend);\n  ' + construction, 1)
                row = 'const pool=frontGates.length?frontGates:allowed.filter(j=>j.kind===gateType);'
                if script.count(row) != 1:
                    raise ValueError('Unexpected construction priority handoff')
                script = script.replace(row, """
   const rearGates=allowed.filter(j=>j.kind===gateType&&rbY(j.y)===37);
   const preferred=navPlan()[3]===1&&rearGates.length?rearGates:frontGates;
   const pool=preferred.length?preferred:allowed.filter(j=>j.kind===gateType);""", 1)
                accepted = 'assignedSite[d.id]={x:p.x,y:p.y};rbClaims[p.x+100*p.y]=d.id;'
                if script.count(accepted) != 1:
                    raise ValueError('Unexpected construction order handoff')
                script = script.replace(accepted, """
    if(p.kind===gateType)debug("NAV_SITE@"+JSON.stringify({time:gameTime,id:d.id,
      site:{x:p.x,y:p.y},row:rbY(p.y),choice:navAction?navAction[3]:null}));
    """ + accepted, 1)
                data = (prefix + '\n' + script).encode('utf-8')
            dst.writestr(name, data)


def parse_log(log):
    marker = '__REPORTextended__'
    if marker not in log:
        raise ValueError('No completed engine report')
    report, _ = json.JSONDecoder().raw_decode(log.split(marker)[-1])
    player = report['playerData'][0]
    if player.get('ai', {}).get('scriptName') != 'LeftSweepReserve.js':
        raise ValueError('Unexpected controller')
    reward = {'winner': 1., 'loser': -1., 'draw': 0.}[player['usertype']]
    records = {'NAV_STEP@': [], 'NAV_ORDER@': [], 'NAV_PROGRESS@': [], 'NAV_BUILD@': [], 'NAV_SITE@': []}
    for line in log.splitlines():
        for tag, rows in records.items():
            if tag in line:
                rows.append(json.JSONDecoder().raw_decode(line.split(tag, 1)[1])[0])
                break
    steps = records['NAV_STEP@']
    for row in steps:
        if (len(row['obs']) != OBSERVATIONS or not all(0 <= x <= 1 for x in row['obs'])
                or len(row['action']) != len(HEADS)
                or any(type(a) is not int or not 0 <= a < n for a, n in zip(row['action'], HEADS))):
            raise ValueError('Invalid navigation sample')
    return steps, reward, records


def play(model, mode='navigation'):
    if mode not in ('navigation', 'cannon'):
        raise ValueError('Unknown navigation profile')
    job = Path('C:/llama/wz-runs') / (mode + '-' + uuid.uuid4().hex)
    job.mkdir()
    make_controller(model, job / 'bot.wz')
    shared.run_engine(job)
    steps, reward, records = parse_log((job / 'engine.log').read_text(encoding='utf-8', errors='replace'))
    if len(steps) < ROLLOUT or not records['NAV_ORDER@']:
        raise ValueError(f'Insufficient live navigation evidence: {len(steps)} steps; {job}')
    return job, steps, reward, records


def update(model, steps, reward):
    if len(steps) < ROLLOUT:
        raise ValueError('Insufficient live navigation samples')
    model.set_logger(configure(folder=None, format_strings=[]))
    buf = model.rollout_buffer
    buf.reset()
    for i, row in enumerate(steps[-ROLLOUT:]):
        obs = np.asarray([row['obs']], dtype=np.float32)
        actions = np.asarray([row['action']], dtype=np.int64)
        with torch.no_grad():
            value, logp, _ = model.policy.evaluate_actions(torch.as_tensor(obs), torch.as_tensor(actions))
        buf.add(obs, actions, np.array([reward if i == ROLLOUT - 1 else 0.], dtype=np.float32),
                np.array([i == 0]), value, logp)
    buf.compute_returns_and_advantage(torch.zeros(1), np.array([True]))
    model.train()
    model.num_timesteps += ROLLOUT


def load_model():
    options = lab_options.from_environment()
    return (PPO.load(CHECKPOINT, env=Shape(), **options) if CHECKPOINT.exists() else
            PPO('MlpPolicy', Shape(), n_steps=ROLLOUT, batch_size=16,
                **{**{'n_epochs': 2}, **options}, policy_kwargs={'net_arch': [16, 16]}, seed=109))


def save(model):
    pending = ROOT / 'navigation_policy_pending.zip'
    model.save(pending)
    pending.replace(CHECKPOINT)


if __name__ == '__main__':
    torch.set_num_threads(1)
    model = load_model()
    if not CHECKPOINT.exists():
        save(model)
    before = [p.detach().clone() for p in model.policy.parameters()]
    job, steps, reward, records = play(model)
    update(model, steps, reward)
    changed = any(not torch.equal(a, b) for a, b in zip(before, model.policy.parameters()))
    save(model)
    progress = sum(r['from'] != r['to'] for r in records['NAV_PROGRESS@'])
    result = dict(job=str(job), decisions=len(steps), reward=reward, weights_changed=changed,
                  timesteps=model.num_timesteps, orders=len(records['NAV_ORDER@']),
                  observed_moves=progress, builds=len(records['NAV_BUILD@']),
                  gate_orders=len(records['NAV_SITE@']),
                  actions=[{str(a): sum(s['action'][i] == a for s in steps) for a in range(n)}
                           for i, n in enumerate(HEADS)])
    with (ROOT / 'navigation_results.jsonl').open('a', encoding='utf-8') as f:
        f.write(json.dumps(result) + '\n')
    print(json.dumps(result), flush=True)
