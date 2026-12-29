# T3 Generation 2 trial

Warzone 2100 version 4.7.0 on RO_1v1Full_FIX with full bases, tech level 1 and Medium difficulty. Each replay header and engine report confirms the 90-minute cap.

In the replays, T3 is Player in slot 0 at the north end of the map. Its opponent starts in slot 1 at the south end. Parent is BFC with training logs enabled. SelfPlay is an earlier T3 build.

**Held-out evaluation** — 2 W / 0 L / 0 D against the unmodified BFC Trainer Rox fixture. The candidate and training files were hashed before the two games and checked again afterwards.

The engine assigned 4 starting seeds across the ten games. Training and evaluation used separate seeds. Games 9 and 10 shared starting seed 1610097421. They are two runs of the same scenario.

**Training** — 8 W / 0 L / 0 D over four self-play and four instrumented BFC games. Only these eight new games could enter experience memory.

| Game | Phase | Opponent | Result | Time | Units killed / lost | Structures killed / lost |
|---:|---|---|---|---:|---:|---:|
| 1 | combat | T3 match498 | Win | 26m 00s | 555 / 164 | 107 / 0 |
| 2 | combat | T3 match1000 | Win | 18m 57s | 378 / 203 | 64 / 0 |
| 3 | combined | BFC with logging | Win | 32m 57s | 549 / 422 | 23 / 0 |
| 4 | combined | BFC with logging | Win | 32m 27s | 555 / 448 | 41 / 0 |
| 5 | combined | T3 initial | Win | 29m 15s | 513 / 408 | 30 / 0 |
| 6 | full | BFC with logging | Win | 34m 48s | 552 / 459 | 61 / 0 |
| 7 | full | BFC with logging | Win | 32m 57s | 547 / 430 | 20 / 0 |
| 8 | full | T3 g1 | Win | 37m 03s | 573 / 490 | 46 / 0 |
| 9 | evaluation | Original BFC | Win | 36m 21s | 603 / 481 | 87 / 0 |
| 10 | evaluation | Original BFC | Win | 30m 09s | 545 / 421 | 38 / 0 |

## Learning and scripted behaviour

Imitation used 25 archived wins by BFC from the earlier series. It inferred 735 production windows and 38,313 tactical labels from replay commands. The labels approximate intention. The internal choices of an uninstrumented bot cannot be recovered from a replay.

T3 uses its original frozen 32-output encoder and two new trainable neural networks. The strategy network chooses anti-armour, siege or combined arms every 30 game seconds. It influences production, target selection and research. The tactical network receives that decision and scores movement, patrol and withdrawal every 500 ms. Native repair, sensor, collision and eligibility rules can override a choice.

The candidate reuses the BFC information, logistics, production and combat routines, including global enemy enumeration. This grants information beyond normal fog of war. The rocket doctrine, research tables and safety rules supply a substantial scripted baseline. The result does not isolate the benefit of the networks or the timer.

The curriculum uses full native matches throughout. Games 1 and 2 train combat with combined arms fixed. Games 3–5 add strategic learning and mixed opposition. Games 6–8 emphasise the terminal result. Only training wins by the instrumented opponent are used as additional teacher demonstrations.

| Update | Tactical decisions trained | Strategic decisions trained | Alternative estimates |
|---|---:|---:|---:|
| g1 | 4542 | 0 | 0 |
| g2 | 6891 | 190 | 93 |
| g3 | 8408 | 211 | 199 |

The policy gradient uses discounted returns and an action-value baseline. The critics also fit earlier recorded training experiences. Rewards include changes in health-weighted forces and infrastructure, movement towards the enemy, and the final engine result. Reinforcements can affect those intermediate measurements.

The 292 alternative-action comparisons use estimates from earlier checkpoints. Each predicts the difference in return between a recorded decision and an unplayed alternative. These predictions have limited data and were never tested by replaying the alternative.

## Checks and limits

Every replay has a distinct verified digest. The audit compared game results, production, research and 500 ms decisions with engine logs and decoded actual order packets. Evaluation used the highest scoring actions and did not change the model, memory or training files.

**Strategic choices** — anti-armour 0, siege 0, combined 134. The final network chose differently from the initial imitation model on 0 of 134 identical recorded inputs.

**Tactical choices** — move 7,980, patrol 0, pull back 0. The final network chose differently from the initial imitation model on 0 of 7,980 identical recorded inputs.

These counts describe network choices before the engine rules apply. The replay files record the resulting orders. Production counts below include requests that might have been interrupted before a unit was built.

- Game 9 issued 667 production orders. The three most common were CyborgChaingun (166), Rocket-LtA-T (68), Cyb-Hvywpn-A-T (65).
- Game 10 issued 576 production orders. The three most common were CyborgChaingun (158), Laser3BEAMMk1 (81), Rocket-LtA-T (66).

Two held-out games cannot establish a reliable win rate. Generalisation to other maps, start positions, opponents and mobile builds remains untested.

## Files

The WZ archive is the exact candidate used for games 9 and 10. The replay archive contains all ten matches. The source archive includes the implementation, instrumented training opponent, weights, experience arrays and detailed verification results. The harness expects the existing Windows and WSL fixture paths. The archive excludes the Warzone executable and training installations.

Candidate SHA-256 is 81a3fcd051db116608a23e628a942dc5350b64078ecfbfe785006c488ee01c09.
