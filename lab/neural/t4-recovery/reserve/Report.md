# T4 Recovery with revised reserves

T4 Recovery is a separate test bot. Keep the original T4 and revision 2 archives. Load only one of these packages at a time because they share the t4.js entry point.

Warzone 2100 4.7.0, RO_1v1Full_FIX, T1, Medium, full bases. T4 Cannon north, unchanged BFC Trainer Rox south. Each game had a 90-minute limit. These are independent headless engine games with different seeds. The sample does not establish a lasting change in win rate.

| Build | W / L / D | Kills / losses | Buildings destroyed | Regroups | Follow-up attacks | Wins after regrouping |
|---|---:|---:|---:|---:|---:|---:|
| T4 | 4 / 4 / 0 | 1838 / 1745 | 115 | 4 | 0 | 0 |
| T4 revision 2 | 3 / 5 / 0 | 1679 / 1946 | 103 | 4 | 1 | 0 |
| Recovery, first test | 3 / 5 / 0 | 1740 / 2017 | 116 | 12 | 11 | 0 |
| Recovery, revised reserve rule | 0 / 3 / 0 | 458 / 973 | 0 | 4 | 1 | 0 |

## What changed

- Launch decisions use healthy fighters, weapons, completed upgrades and gate pressure. The size of the visible enemy group alone cannot trigger a launch. The bot continues to recognise rockets after choosing its opening.
- The old withdrawal required numerical superiority by the visible enemy even after severe attrition. In all eight prior retreats only 13–26 full-health equivalents remained in the combat group. The revised decision looks for sustained contact and declining friendly combat strength earlier. It does not score disappearing enemy units as kills.
- The old rally counted fresh production. The new log tracks each original fighter by ID, including trips to a repair centre. A stalled return is distinguished from a completed one. The bot protects the gates during recovery and checks the rebuilt force against its earlier strength and recent pressure before another push.
- The original opening, research and production options, firing controller and model parameters are retained. The new recovery rules are scripted. The neural policies ran with frozen weights and were checked against the recorded inputs. These games did not train the model.

## Follow-up decision

The first recovery test produced 11 follow-up attacks, all in losses. Returning units crossed the wall but each later attack required a smaller army. The reserve revision keeps the highest strength reached across attacks. It requires 80% of that strength in healthy fighters at home, with a target between 80 and 104 adjusted for available unit slots. It also requires a 12-second settling period, adequate weapon upgrades and a margin over recently observed gate pressure. When the enemy approaches, the defenders stand closer to the wall to reduce their range disadvantage. The control rules are fixed for this test.

All eleven understrength follow-up decisions from the first batch were rejected in isolated tests even with the settling period already satisfied. The three fresh matches below use the exact revised package. The first eight games are reported separately and do not score this package.

- Game 1 had a retreat and no second push. Peak healthy fighters recorded at home during recovery was 69.
- Game 2 had a retreat and no second push. Peak healthy fighters recorded at home during recovery was 84.
- Game 3 at 17:26. 87 healthy fighters were home, with a minimum reserve of 87 and 12 recent gate contacts. The settling period lasted 139 s before the order.
No comeback win was observed with this package.

## Individual engine results

| Replay | T4 / BFC | Result | Time | Kills / losses | Buildings destroyed | First push | Force at retreat | Across wall / outside at call | Follow-up attacks |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| [1](replays/Game-01.wzrp) | Yellow / Cyan | Loss | 23:30 | 150 / 315 | 0 | 12:00 | 44.5 | 45 / 48 | 0 |
| [2](replays/Game-02.wzrp) | Blue / Red | Loss | 25:24 | 122 / 337 | 0 | 12:04 | 60.4 | 64 / 67 | 0 |
| [3](replays/Game-03.wzrp) | Pink / Yellow | Loss | 24:18 | 186 / 321 | 0 | 12:12 | 62.8/34.1 | 103 / 109 | 1 |

## Recovery evidence

In 3 games the bot ordered a retreat. Across 4 withdrawals, 212 of 224 fighters originally beyond the line were subsequently observed at or behind it. Of those, 161 also had an earlier individual gate move confirmed in the replay. On follow-up pushes, 55 returning fighters received an accepted attack order.

Counts are per withdrawal. A fighter may be involved in more than one. Units already in the repair queue at withdrawal are outside the tracked combat group. Missing fighters are unconfirmed. A follow-up attack is a new launch decision. Accepted orders alone cannot establish hits or kills. The force at retreat is the sum of each active fighter’s fractional health, excluding the repair queue. Slash-separated numbers show successive withdrawals.

## Checks

All 3 replays were checked against native game results, script identities, the map checksum, starting slots and recorded orders. The opening checks cover 15 trucks including the four original trucks, six gate tiles, the defensive line, four service trucks and five repair centres. The engine recorded 302 distinct fighters or workers with health increases near the same centre across consecutive snapshots, counted once per game.

Needle Gun research finished in 3 games. The factories completed 63 Needle tanks and 52 rail cyborgs. All 17 tank and cyborg options passed isolated factory tests, which check availability separately from actual match production.

See games.csv for exact times, gameNN/recovery.json for unit IDs and orders, and gameNN/evidence.json for research, production and attacks. The source archive contains the local evaluation scripts and native evidence. Reproduction requires the existing WSL engine and benchmark paths.

Package SHA-256 8dc5af1962c6b6cdaf9d411e83ba7e37c7efb01e3bfe665f94a12011f6a152a2
