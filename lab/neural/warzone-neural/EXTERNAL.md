# External PPO in Warzone Neural Lab

Open [Neural Lab](http://127.0.0.1:11625/) or run [Open Neural Lab.cmd](Open%20Neural%20Lab.cmd). Select External PPO, select the match limit and click Start training. Stop after match lets the active match finish. The policy resumes from external_policy.zip. The separate saved versions are immutable snapshots. Selecting a saved version for upload does not switch the training checkpoint.

## Control and learning

The local Python process reads 26 features every ten game seconds. A two-layer actor with 64 hidden units per layer chooses one shared army destination on a 5 by 7 grid, Move or Scout, research priority, desired production mix and gate row priority. GateHold still supplies the tech lists, structure locations, truck logic and designs. The adapter offsets each unit and checks reachability. Warzone performs pathfinding and firing. A separate value network estimates returns. The actor started from fresh weights, independent of Version4.

After each complete game the trainer matches the engine acknowledgements to the Python replies and checks movement samples. It trains on all acknowledged steps using PPO. The terminal reward is +1 for a win, -1 for a loss and 0 for a draw. Earlier rewards are 0.001 times the change in surviving armed units plus 0.0005 times the change in structure count. An update is saved after a loss too. The newest checkpoint is not necessarily the strongest.

The lab runs a headless local Warzone 4.7 fixture through Ubuntu-24.04 in WSL. It depends on the existing WSL game kit, C:\llama\install\wz, and the pinned GateHold archive in ..\BrutalRush. The controller under training needs its live Python process. Use Create version to generate a self-contained bot with deterministic JavaScript inference and a copy of its training checkpoint.

## Evidence

The two completed training matches against bfc_trainer.js were losses at 18:00 and 19:03. The first collection and update were run as separate steps. The second ran through the dashboard. One earlier interrupted bridge trial was excluded. The two full matches recorded 223 decisions and 3,009 accepted unit orders. In 2,503 of 2,832 follow-up observations the unit was closer to its assigned target. Repeated observations can refer to the same unit.

The export ExternalTrial1 matched the Python actor's preferred actions on all 223 captured observations. It selected a single destination in its standalone game, (32, 134), across all 114 decisions. It lost at 18:54. GateHold lost at 25:30 and Version4 at 24:00. These are single tests on RO_1v1Full_FIX. No improved win rate has been established. No VPS changes were made.

See external_results.jsonl and external_bench.jsonl for job paths under C:\llama\wz-runs. Training folders hold controller.jsonl, experience.jsonl, engine.log, before.zip, after.zip, proof.json, outcome.json and match.wzrp. The dashboard replay links were checked against the saved files. Replay playback was not tested.

## Local checks

Run from this directory with the dashboard online. The first two commands perform checks. The last command starts a separate evaluation game without training.

~~~powershell
.\.venv\Scripts\python.exe -m unittest discover -q
.\.venv\Scripts\python.exe verify_external.py ExternalTrial1
.\.venv\Scripts\python.exe external_bench.py snapshot=ExternalTrial1
~~~
