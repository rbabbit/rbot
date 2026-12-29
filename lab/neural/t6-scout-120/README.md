# T6 scouting and support on RO 1v1

[Checkpoint 016](checkpoints/016/) contains the trained controller and optimizer state used for the VPS seed. [T5 checkpoint 060](../t5-comparison/checkpoints/060/) is the parent. [Generation 2](../warzone-neural/t3_learning/generation2/) holds the T6 scripts. The local harness uses t4.js as its entry point. See [live integration](../../../engine/live/README.md) for the embedded build and private state.

On Warzone 4.7.0, T6 played north on RO_1v1Full_FIX with full bases, T1, high power and a 90-minute limit. The south player approximated a human cannon and flamer strategy using recorded production and research orders. Each new push required 120 assembled combat units. The previous smaller-army trial is excluded. The adjacent t6-scout directory retains the command cache and baseline provenance required by the offline scripts.

| Games | Policy | Wins | Losses | Draws |
| --- | --- | ---: | ---: | ---: |
| 1–16 | Two training batches of eight | 8 | 6 | 2 |
| 17–20 | Frozen checkpoint 016 | 3 | 1 | 0 |

[Results](results.json) · [Updates](training.json) · [Replays](replays/) · [Local dashboard snapshot](Progress.html)

Game 1 was recovered from the same native recording after correcting the factory ID and weapon fields in the verifier. Each numbered folder contains the tested package with its own sampling seeds, the decisions and the result. Use the checked-in replays instead of the original scratch paths in the reports. Run python3 -B engine/live/check_t6.py from the repository root for a read-only check.

All 20 games chose the same opening tactical policy. The support model increased its general flamer preference. The four evaluation games do not establish a specific counter to enemy flamers. Local movement training is disabled. The scripted raid and the learned decision to withdraw are separate. In [game 18](replays/18.wzrp) the raid started at 6:37 and the first withdrawal came at 11:45. A future comparison should measure how often a withdrawal gives up a winning position. No additional games were launched for deployment.
