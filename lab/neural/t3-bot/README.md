# t3-bot and the learning experiment

The working version is **t3-bot**. The Lab stores immutable versions, so its renamed package has its own ID. Its controller and checkpoint are byte-identical to the retained BFC-Native-02 snapshot. The AI manifest and display name changed. BFC remains the separate opponent. Neither the lobby nor the opponent was updated.

The current experimental candidate lives under `t3-bot/learning/round2`. Its standalone `t3-learn.wz` runs a different neural network. Use the Python scripts below for training. The Lab's older Combined PPO trainer cannot load this model. The learner runs only on the 37 by 150 ground fixture with a two-player setup. The matches used RO_1v1Full_FIX, full bases, T1, player 0 on the installed headless Warzone 4.7.0 engine. The master archive was checked for script API names and stat IDs. No game was played on master.

## What learns

The seed imitates actual accepted decisions from six archived games. Two others measure imitation error. The name seed.js identifies the first experimental controller for reproducibility. The first four new games supply the first outcome update. A separate instrumented copy of the original bot supplied three more demonstration matches. Two teach weapon reach, targeting and vehicle design, and one helps choose which outputs to retain. The earlier research output was retained after the newer fit degraded validation. Four more games supplied the second outcome update. Two fresh games evaluate round2.

The current agent chooses per-unit orders, map coordinates, visible targets, truck jobs, construction types and sites, research, spending order, ground weapons, vehicle bodies, propulsion and cyborg production. There is no fixed opening, forced wall row, army-size trigger or scripted combat fallback. The controller still defines available types of action, a six-second decision interval, the map dimensions and native checks. It excludes aircraft, pure AA designs, multi-turret tanks and other unmodelled actions. It does not coordinate a common destination across the army. Its observations are partial.

The trainer checks each accepted game's native score, replay, package, legal choices and action probabilities. The policy is fixed during a match. A separate command updates it between batches. The outcome is +1, 0 or -1, with up to 0.2 each for relative unit and structure kills versus losses. A clipped policy gradient uses batch-relative returns, averaging by head and match. Rejected calls are recorded and omitted from the update. The signal is coarse. A change in preferences does not prove that strength improved. No benchmark promotion is automatic.

## Local use

Run from C:\timerApp\warzone-neural in PowerShell with the existing virtual environment, WSL fixture and local evidence.

```powershell
.\.venv\Scripts\python.exe -B t3_learning/verify.py %USERPROFILE%/Downloads/warzone2100-master.zip
```

For further practice, keep the evaluation directory unchanged. Copy only model.json and t3-learn.wz from round2 into a fresh sibling directory named practice, then run the following.

```powershell
.\.venv\Scripts\python.exe -B t3_learning/play.py practice practice practice practice
.\.venv\Scripts\python.exe -B t3_learning/train.py practice next
```

Use a fresh destination for every update. For review, verification.json summarises the native results. Each verified.json includes the original job paths with the engine logs, telemetry and replays. The source archive leaves these large game logs, the installed engine, the original archive and the Python environment on the development PC.
