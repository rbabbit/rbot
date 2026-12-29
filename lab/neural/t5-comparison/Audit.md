# T5 Cannon against BFC Trainer Rox

Warzone 2100 4.7.0, RO_1v1Full_FIX, full bases, T1, north Cannon vs south original BFC Trainer Rox on Medium. Each game had a 90-minute limit. All 100 counted games had distinct engine seeds. The 20 evaluation pairs shared timing sampler seeds and had different engine seeds.

| Group | Wins | Losses | Draws | Unit kills | Units lost | Enemy structures destroyed |
|---|---:|---:|---:|---:|---:|---:|
| T5 training | 42 | 18 | 0 | 12,899 | 12,554 | 1,750 |
| T5 frozen | 15 | 5 | 0 | 4,439 | 3,806 | 547 |
| T4 frozen | 12 | 8 | 0 | 4,456 | 4,374 | 494 |

T5 won three more games and lost 568 fewer units. Both bots won 11 pairs and both lost four. T5 alone won four pairs and T4 alone won one. Twenty games per bot on one map are insufficient to establish a lasting advantage. Neither this comparison nor the training win rate isolates the effect of training from the additional T5 logic. An untrained T5 control would be needed to measure that effect on win rate.

## What changed

I verified the game packages, engine reports, logs, seeds and replay hashes, then reproduced the eight checkpoint updates in memory from all 60 training games. All eight states matched exactly. All 40 comparison games used the corresponding frozen weights. The pilot with incorrect repair logging and attempt 61 with a BFC dumbResearch.js exception at line 172 were excluded. Attempt 62 filled training slot 60.

Scoring the same T5 evaluation inputs with the same random draws using pre-training and final T5 weights changed 637 of 3,051 choices associated with accepted actions. Each window counts once. A different selection can still produce the same order under game constraints. These are single-decision comparisons on recorded states. They cannot predict a different match result.

| Decision group | Training windows | Eval windows | Changed |
|---|---:|---:|---:|
| Trucks | 560 | 173 | 63 |
| Defences | 300 | 99 | 44 |
| Power budget | 2,088 | 676 | 83 |
| Tank and cyborg mix | 1,091 | 366 | 156 |
| Repairs | 1,794 | 574 | 96 |
| Research | 598 | 168 | 40 |
| Weapon | 1,009 | 362 | 50 |
| Flanking | 822 | 258 | 16 |
| Target | 1,257 | 375 | 89 |

The separate timing network changed 15 of 996 hold or launch choices and 1 of 606 continue or withdraw choices. The opening, legal options and safety checks remain scripted.

- [Replay 64](replays/64.wzrp) at 13:35. Attack probability rose from 10.38% to 25.63%. A draw of 11.20% switched hold to launch. The engine log shows the neural counterattack, movement and subsequent attack orders. T5 won at 16:48.
- [Replay 77](replays/77.wzrp) at 12:17. The trained research choice switched from the default branch to Twin Assault Cannon priority. A lab took that order, research finished at 14:37 and the first of five tanks completed at 15:24. The original branch might also have researched it. T5 won at 15:57.
- [Replay 100](replays/100.wzrp) at 7:25. An early attack was followed by withdrawal at 7:45. T5 lost without destroying a structure. Four of five T5 losses had zero enemy structures destroyed. Both T5 attacks before 10 minutes ended in losses. These are observations, not a proposed time rule.

## Handover

Preserve [T5 after 60 games](checkpoints/060/T5.wz), [initial T5](checkpoints/000/T5.wz), and [T4 after 156 games](t4-frozen/T4.wz). These are benchmark packages with the harness entrypoint t4.js. [Identities](frozen.json) and [match results](results.json) identify the exact builds and replays. Replay file numbers refer to attempts, not scoreboard slots.

Review the four failed pushes against successful ones before altering the attack policy. T5 produced Needle Gun tanks in 3 of 20 evaluation games versus 7 for T4. Neither reached completed Rail Gun, Gauss or Plasma Cannon tanks. The third defence option had no accepted evaluation windows. These paths deserve review before claims of broad adaptability. No additional games, new training or live deployment were performed for this audit.
