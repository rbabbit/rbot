"""Independent staging training for the saved flamer+cannon controller."""
import hashlib
import json
from pathlib import Path

import torch
from stable_baselines3 import PPO

import lab_options
import train_navigation as navigation

ROOT = Path(__file__).resolve().parent
CHECKPOINT = ROOT / 'cannon_policy.zip'
SEED = ROOT / 'bot-versions' / '6a570fec30cc421b9d4ca9b3429e4d41'


def load_model():
    if CHECKPOINT.exists():
        source = CHECKPOINT
    else:
        manifest = json.loads((SEED / 'manifest.json').read_text(encoding='utf-8'))
        source = SEED / 'policy.zip'
        if (manifest['name'] != 'Version4' or manifest['mode'] != 'navigation'
                or hashlib.sha256(source.read_bytes()).hexdigest() != manifest['policy_sha256']):
            raise ValueError('The frozen Version4 seed does not match its manifest')
    return PPO.load(source, env=navigation.Shape(), **lab_options.from_environment())


def make_controller(model, destination):
    navigation.make_controller(model, destination)


def main():
    torch.set_num_threads(1)
    model = load_model()
    before = [p.detach().clone() for p in model.policy.parameters()]
    job, steps, reward, records = navigation.play(model, mode='cannon')
    navigation.update(model, steps, reward)
    changed = any(not torch.equal(a, b) for a, b in zip(before, model.policy.parameters()))
    pending = ROOT / 'cannon_policy_pending.zip'
    model.save(pending)
    pending.replace(CHECKPOINT)
    result = dict(job=str(job), decisions=len(steps), reward=reward, weights_changed=changed,
                  timesteps=model.num_timesteps, seed='Version4',
                  orders=len(records['NAV_ORDER@']), builds=len(records['NAV_BUILD@']),
                  gate_orders=len(records['NAV_SITE@']),
                  observed_moves=sum(r['from'] != r['to'] for r in records['NAV_PROGRESS@']))
    with (ROOT / 'cannon_results.jsonl').open('a', encoding='utf-8') as f:
        f.write(json.dumps(result) + '\n')
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
