# T4 Recovery

T4 Recovery is a separate test bot. Keep the original T4 and revision 2 archives. Load only one of these packages at a time because they share the t4.js entry point.

Warzone 2100 4.7.0, RO_1v1Full_FIX, T1, Medium, full bases. T4 Cannon north, unchanged BFC Trainer Rox south. Each game had a 90-minute limit. These are independent headless engine games with different seeds. The sample does not establish a lasting change in win rate.

| Build | W / L / D | Kills / losses | Buildings destroyed | Regroups | Follow-up attacks | Wins after regrouping |
|---|---:|---:|---:|---:|---:|---:|
| T4 | 4 / 4 / 0 | 1838 / 1745 | 115 | 4 | 0 | 0 |
| T4 revision 2 | 3 / 5 / 0 | 1679 / 1946 | 103 | 4 | 1 | 0 |
| T4 Recovery | 3 / 5 / 0 | 1740 / 2017 | 116 | 12 | 11 | 0 |

## What changed

- Launch decisions use healthy fighters, weapons, completed upgrades and gate pressure. The size of the visible enemy group alone cannot trigger a launch. The bot continues to recognise rockets after choosing its opening.
- The old withdrawal required numerical superiority by the visible enemy even after severe attrition. In all eight prior retreats only 13–26 full-health equivalents remained in the combat group. The revised decision looks for sustained contact and declining friendly combat strength earlier. It does not score disappearing enemy units as kills.
- The old rally counted fresh production. The new log tracks each original fighter by ID, including trips to a repair centre. A stalled return is distinguished from a completed one. The bot protects the gates during recovery and checks the rebuilt force against its earlier strength and recent pressure before another push.
- The original opening, research and production options, firing controller and model parameters are retained. The new recovery rules are scripted. The neural policies ran with frozen weights and were checked against the recorded inputs. These games did not train the model.

## Individual engine results

| Replay | T4 / BFC | Result | Time | Kills / losses | Buildings destroyed | First push | Force at retreat | Across wall / outside at call | Follow-up attacks |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| [1](replays/Game-01.wzrp) | Green / Red | Loss | 24:42 | 231 / 331 | 0 | 12:21 | 57.4/48.7 | 104 / 115 | 2 |
| [2](replays/Game-02.wzrp) | Grey / Yellow | Win | 15:57 | 246 / 128 | 39 | 12:10 | – | 0 / 0 | 0 |
| [3](replays/Game-03.wzrp) | Red / Orange | Win | 16:12 | 211 / 124 | 26 | 12:46 | – | 0 / 0 | 0 |
| [4](replays/Game-04.wzrp) | Black / Yellow | Loss | 24:27 | 225 / 330 | 0 | 12:04 | 61.6/39.4 | 105 / 112 | 2 |
| [5](replays/Game-05.wzrp) | Green / Black | Loss | 24:33 | 201 / 317 | 0 | 13:01 | 64.0/45.0 | 114 / 127 | 2 |
| [6](replays/Game-06.wzrp) | Blue / Black | Loss | 25:27 | 191 / 341 | 0 | 12:08 | 64.0/45.4/31.1 | 143 / 158 | 3 |
| [7](replays/Game-07.wzrp) | Green / Grey | Loss | 24:03 | 209 / 320 | 0 | 12:00 | 60.9/42.4/34.5 | 132 / 153 | 2 |
| [8](replays/Game-08.wzrp) | Blue / Black | Win | 16:33 | 226 / 126 | 51 | 12:14 | – | 0 / 0 | 0 |

## Recovery evidence

In 5 games the bot ordered a retreat. Across 12 withdrawals, 598 of 665 fighters originally beyond the line were subsequently observed at or behind it. Of those, 462 also had an earlier individual gate move confirmed in the replay. On follow-up pushes, 509 returning fighters received an accepted attack order.

Counts are per withdrawal. A fighter may be involved in more than one. Units already in the repair queue at withdrawal are outside the tracked combat group. Missing fighters are unconfirmed. A follow-up attack is a new launch decision. Accepted orders alone cannot establish hits or kills. The force at retreat is the sum of each active fighter’s fractional health, excluding the repair queue. Slash-separated numbers show successive withdrawals.

## Checks

All 8 replays were checked against native game results, script identities, the map checksum, starting slots and recorded orders. The opening checks cover 15 trucks including the four original trucks, six gate tiles, the defensive line, four service trucks and five repair centres. The engine recorded 493 distinct fighters or workers with health increases near the same centre across consecutive snapshots, counted once per game.

Needle Gun research finished in 5 games. The factories completed 126 Needle tanks and 105 rail cyborgs. All 17 tank and cyborg options passed isolated factory tests, which check availability separately from actual match production.

See games.csv for exact times, gameNN/recovery.json for unit IDs and orders, and gameNN/evidence.json for research, production and attacks. The source archive contains the local evaluation scripts and native evidence. Reproduction requires the existing WSL engine and benchmark paths.

Package SHA-256 75971725969dd712fc4b5d2e272ec2670d1092374ec5329d4575588eb2f8e55d
