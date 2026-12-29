"""Bounded PPO settings supplied to a new training run."""
import json
import os

DEFAULTS = dict(learning_rate=0.0003, ent_coef=0.0, n_epochs=2)
CHOICES = dict(learning_rate=(0.0001, 0.0003, 0.001), ent_coef=(0.0, 0.01, 0.05), n_epochs=(1, 2, 4))


def validate(values):
    if not isinstance(values, dict) or set(values) - set(DEFAULTS):
        raise ValueError('Invalid PPO settings')
    result = {**DEFAULTS, **values}
    if any(type(result[k]) not in (int, float) or result[k] not in choices for k, choices in CHOICES.items()):
        raise ValueError('Unsupported PPO setting')
    result['n_epochs'] = int(result['n_epochs'])
    return result


def from_environment():
    raw = os.environ.get('WZ_LAB_SETTINGS')
    return validate(json.loads(raw)) if raw else {}
