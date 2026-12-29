# GateHold combined training

Open **Open Neural Lab.cmd** on this PC. Use **VPS learning** for public results and **Overview** for local practice. The launcher selects a compatible local server. During this rollout the new server is at http://127.0.0.1:11631/#mp.

## Public games

GateHoldJoint2 is a recording version. The VPS runs the embedded JavaScript network with fixed weights for an entire game. It samples actions, then records observations, probabilities, accepted movement counts and timestamps. No connection to the PC is required to play. When the local Lab is running and automatic training is enabled it checks the VPS every 90 seconds. Already running rooms keep their bot.

Only finished RO 1v1 games with a single recorded winner, a matching version and a usable trace enter PPO. A game with no accepted movement is skipped. The Lab checks the version files, time window, action sequence, map, destinations, role counts and logged action probabilities. A lobby result can still include an early departure. A win in the table alone says little about playing strength.

The automatic batch setting counts newly imported matches. Each fit starts from the exact policy that played those matches and includes the full set of distinct eligible games for that version. For example, after a second match the learner refits the parent on games 1 and 2 together. It never feeds game 2 to a different policy as fresh experience. Earlier candidates are preserved. To collect experience from a new generation, select that version in the lobby. The working local model and deployed lobby are independent.

1. Choose a candidate under **VPS learning** and click **Test copy locally**. The Lab plays against BFC and the parent, or GateHold for a first-generation copy. These games do not train the network.
2. Compare results and download replays under **Overview → Saved bot tests**. A time limit means no winner. Repeated games are needed to compare performance.
3. Use **Upload to VPS**, then open https://wz2100.uk/lobby. Stop hosting and wait for games to finish. Choose RBot 1v1, the exact bot version, then Host.
4. To roll back, repeat with the previous version. For the original host configuration, choose Original RBot and RBot Learning. Avoid Kill all hosts.

## What learns

The combined policy uses 38 inputs and 16 categorical outputs. Each observation covers the army, power, structures, gates, research readiness and visible threats. The outputs choose lane, objective, movement order, research priority, unit mix, gate row, research budget, research ordering, resource priority, construction, combat production, repair urgency, scouting allocation, defence allocation, retreat threshold and spacing. The initial rally and push preference used 90 frames from one local navigation win. The other choices started from preset probabilities.

New combined exports use combined_base.js, combined_production.js and combined_orders.js. The controller samples every ten game seconds. For BFC, an active advance can continue for up to six decisions. A push needs 42% of the force cap to launch and 18% to continue, using a maximum cap of 150. These values are tuning choices. Local engagement, regrouping, emergency builder safety, weapon choice, early research and repairs are scripted. The model selects strategic controls. Its credit mask identifies which choices the controller used. Held routes and research plans credit the original decisions. Older packages keep their original JavaScript.

Combined PPO verifies the full logged sampling probability and optimises a clipped likelihood ratio over credited choices. The outputs share hidden layers. A win contributes +1, a loss -1 and a draw or timeout zero. Group advances must persist across consecutive samples. Verified local end reports provide credited kills, lost droids and structure totals once per match. A destroyed-object event can include recycling and contributes no kill reward. Games without trusted terminal counters, including ordinary VPS traces, omit combat and structure shaping. Total shaping is bounded to half a point before discounting.

## Local BFC comparisons

Run `.\.venv\Scripts\python.exe -B bfc_train.py --fresh t3-bot --minutes 60` from the Neural Lab folder to start a separate practice run. It copies the named model into a new combined export with the current controller. The new evidence folder is printed at startup and contains progress.html, the match ledger and the stop command. Earlier practice folders remain untouched. The first eight games generate a candidate. Later rounds compare eight new candidate games against eight games with the fixed initial weights. Only the candidate games train the next experimental version. Promotion requires at least two wins, more wins than the control and a better points total. A win earns two points, a draw or timeout one and a loss zero. Training ends on promotion, time limit or stop. These local runs do not replace the public bot.

`node check_combined_native.cjs` exercises rare controller states with simulated inputs. Run `.\.venv\Scripts\python.exe -B verify_native_bfc.py ..\wz-bfc-fix\comparison` to verify the separate 16-match comparison on this PC. The original model archives, logs and reference ZIP must be available.

## Local practice and evidence

New combined multiplayer copies and completed local combined training batches with a trained parent queue a six-game comparison on this PC. Stopping a local training run early saves progress without scheduling its benchmark. Compare plays two copies against each of BFC, GateHold and Version4 in separate games with independent action sampling. Both start on the same side. The saved reference for that parent changes only after a complete three-opponent panel with more wins and no additional losses. No host changes are automatic. The comparison record is under comparisons. Its states count describes preferred actions, not how often stochastic play selected them. A small batch cannot establish strength.

Local Combined PPO uses its own combined_policy.zip and reads the game through a Python bridge. Rotate cycles BFC, self-play against a frozen copy, original GateHold and Version4. Older modes are isolated. Creating a regular version under Bot versions uses deterministic inference. Use **VPS learning → Create another recording bot** to get a sampling version with multiplayer telemetry.

The public trace cache is in multiplayer. Saved versions are in bot-versions under their IDs. To verify a trained game, run the virtual environment Python with audit_mp.py and the game number. It writes a report in multiplayer with the version hashes, step counts, accepted orders and comparisons on the game observations. The Lab needs the existing SSH configuration and local training dependencies. Check VPS profile space periodically. Training data, verification reports and replay files are separate.
