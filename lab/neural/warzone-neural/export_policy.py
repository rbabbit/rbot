"""Export SB3's discrete MLP actor for dependency-free JS inference."""
import json
from pathlib import Path
from stable_baselines3 import PPO

root = Path(__file__).resolve().parent
model = PPO.load(root / "match_policy.zip", device="cpu")
policy = model.policy
if policy.observation_space.shape != (3,):
    raise ValueError("Unexpected observation shape")
layers = []
for module in policy.mlp_extractor.policy_net:
    if module.__class__.__name__ == "Linear":
        layers.append({"weights": module.weight.detach().cpu().tolist(),
                       "bias": module.bias.detach().cpu().tolist()})
    elif module.__class__.__name__ == "Tanh":
        layers.append({"activation": "tanh"})
    else:
        raise ValueError("Unsupported layer " + str(module))
head = policy.action_net
layers.append({"weights": head.weight.detach().cpu().tolist(),
               "bias": head.bias.detach().cpu().tolist()})
data = json.dumps(layers, separators=(",", ":"))
js = """// Exported from the saved PPO actor. Inputs must match training.
const neuralLayers = """ + data + """;
function neuralLogits(input) {
    let x = input.slice();
    for (const layer of neuralLayers) {
        if (layer.activation === "tanh") x = x.map(v => Math.tanh(v));
        else x = layer.weights.map((row, i) =>
            row.reduce((sum, w, j) => sum + w * x[j], layer.bias[i]));
    }
    return x;
}
if (typeof module !== "undefined") module.exports = {neuralLogits};
"""
(root / "policy_actor.js").write_text(js, encoding="utf-8")
import numpy as np
import torch
test = np.array([[0.5, 0.5, 0.0], [0.0, 1.0, 0.5]], dtype=np.float32)
with torch.no_grad():
    logits = policy.action_net(policy.mlp_extractor.forward_actor(
        policy.extract_features(torch.as_tensor(test))))
(root / "actor_reference.json").write_text(json.dumps(
    {"inputs": test.tolist(), "logits": logits.cpu().tolist()}), encoding="utf-8")
