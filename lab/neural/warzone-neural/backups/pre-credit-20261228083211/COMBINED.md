# GateHold combined training

Open **Open Neural Lab.cmd** on this PC. Use **VPS learning** for public results and **Overview** for local practice. The launcher selects a compatible local server. During this rollout the new server is at http://127.0.0.1:11629/#mp.

## Public games

GateHoldJoint2 is a recording version. The VPS runs the embedded JavaScript network with fixed weights for an entire game. It samples actions, then records observations, probabilities, accepted movement counts and timestamps. No connection to the PC is required to play. When the local Lab is running and automatic training is enabled it checks the VPS every 90 seconds. Already running rooms keep their bot.

Only finished RO 1v1 games with a single recorded winner, a matching version and a usable trace enter PPO. A game with no accepted movement is skipped. The Lab checks the version files, time window, action sequence, map, destinations, role counts and logged action probabilities. A lobby result can still include an early departure. A win in the table alone says little about playing strength.

Automatic training uses all unused games from the currently selected recording bot once the batch size is reached. The PC saves a candidate named MP followed by the parent ID prefix and last game number. The parent and its saved weights stay intact. Further candidates from the same live parent are independent. To accumulate learning over generations, test a candidate, upload it and choose it as the next public parent. Manual training lets you name a candidate yourself. The Lab does not promote a bot automatically.

1. Choose a candidate under **VPS learning** and click **Test copy locally**. The Lab plays against BFC and the parent, or GateHold for a first-generation copy. These games do not train the network.
2. Compare results and download replays under **Overview → Saved bot tests**. A time limit means no winner. Repeated games are needed to compare performance.
3. Use **Upload to VPS**, then open https://wz2100.uk/lobby. Stop hosting and wait for games to finish. Choose RBot 1v1, the exact bot version, then Host.
4. To roll back, repeat with the previous version. For the original host configuration, choose Original RBot and RBot Learning. Avoid Kill all hosts.

## What learns

The combined policy uses 38 inputs and 16 categorical outputs. Each observation covers the army, power, structures, gates, research readiness and visible threats. The outputs choose lane, objective, movement order, research priority, unit mix, gate row, research budget, research ordering, resource priority, construction, combat production, repair urgency, scouting allocation, defence allocation, retreat threshold and spacing. The initial rally and push preference used 90 frames from one local navigation win. The other choices started from preset probabilities.

The controller samples every 10 game seconds. Scripts hold a route for 30 seconds, preserve the first research plan for three minutes and update research priorities each minute afterwards. Scripts also allocate units, check reachable tiles, use minimum force thresholds, park builders and implement GateHold designs, site lists and research prerequisites. Some sampled outputs have no effect when their task is unavailable or the previous plan is still active. The game handles pathfinding and firing.

The learner uses a PPO actor and critic. The final reward is +1 for a win or -1 for a loss. A local time limit gives zero terminal reward. Smaller rewards use changes in surviving armed units and structure counts. These rewards may favour survival over attacking. A weight update alone is no guarantee of improvement.

## Local practice and evidence

Local Combined PPO uses its own combined_policy.zip and reads the game through a Python bridge. Rotate cycles BFC, self-play against a frozen copy, original GateHold and Version4. Older modes are isolated. Creating a regular version under Bot versions uses deterministic inference. Use **VPS learning → Create another recording bot** to get a sampling version with multiplayer telemetry.

The public trace cache is in multiplayer. Saved versions are in bot-versions under their IDs. To verify a trained game, run the virtual environment Python with audit_mp.py and the game number. It writes a report in multiplayer with the version hashes, step counts, accepted orders and comparisons on the game observations. The Lab needs the existing SSH configuration and local training dependencies. Check VPS profile space periodically. Training data, verification reports and replay files are separate.
