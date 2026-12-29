# Dumbot Cannon versus BFC

Local Warzone 2100 4.7.0 headless skirmishes on RO_1v1Full_FIX, T1, full bases, 30 minutes of simulated time. Dumbot starts in slot zero with four trucks and BFC in slot one. These are separate unpaired matches on one side of one map. Match results use the engine's extended report, including droidsLost and kills. The terminal score is never inferred from kills. The game reports an unresolved time limit as a draw in the runner.

## Groups

1. Ten baseline games. The supplied dumb25a ZIP is pinned by its SHA-256 in match.py. The test loader accepts a single JS file, so the original include files are concatenated in order. The local player name is Player. The harness supplies the bot's built-in Cannon option (schema 1) explicitly and logs the configuration and production events. The baseline retains all original game decisions.
2. Five feedback games. The adapter explores a subset of the native options and records the outcomes. Every 12 seconds the tactical group can use either native attack or native defence. Research can select from the three highest ranked available topics. Vehicle production can select among up to three available guns from the native list. Cyborgs retain the original Cannon and early flamer options. Builders, special units, repairs, individual orders, targeting and pathfinding remain Dumbot's. The original script uses its usual enemy queries. This is not a visibility-restricted ladder test.
3. Ten separate games with one frozen learned package. No evaluation results feed back into the trained checkpoint. The same learning method as the earlier t3 experiment is applied with fresh weights on these Cannon games. It uses the same observer, four neural forecasters, behaviour training weighted by unit exchange rates, and local error correction. The native binary group choice replaces t3's nine order clusters. This preserves Dumbot's actual tactics and restricts the learner to its existing options.

## Training

The first four feedback matches fit the forecasters. The fifth provides a forecast check before incorporation into the updated checkpoint. The heads predict changes in unit losses, health-weighted combat force and estimated kills over 24 seconds for plans, 45 for production and 90 for research. The ranking uses expected kill and loss differences alongside native and learned preferences. The in-game learner corrects future loss estimates as delayed observations arrive. Cross-game learning requires the local trainer. Terminal kills are exact, while short-window kills use interpolated engine counters and disappearance counts can include recycling. Shared outcomes for simultaneous choices do not establish a single choice's causal effect.

The baseline and candidate comparison includes the effect of the adapter and learning together. It does not isolate the neural network from timing changes in group decisions. The headless script entry point rbot3.js is shared by the packages. Only one belongs in a fixture at once.

## Evidence

The archive contains native replays, engine reports, controller logs, checkpoints, test packages, source scripts and a CSV table. The practice environment needs the installed local WSL Warzone fixture and Python environment, Node, the original supplied ZIP and the existing parent experiment's statistics catalogue. The second supplied ZIP is a Survival mod and does not participate.

The original BFC files, installed t3-bot package and production services are unchanged. The scripts operate in the local warzone-neural environment. Use report.py to recheck the original local evidence. Learned options and actual outcomes are separated in details.json. The baseline has no instrumentation for plan selections and delayed feedback, so zeroes there mean unmeasured.