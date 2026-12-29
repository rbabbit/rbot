# T4 Command

Keep original T4 as the recommended build. The new bot lost five of eight matches and had a worse kill-to-loss ratio. The distance feature uses home Y in both the training reader and the live controller. Two synthetic observations passed all 12 cross-language input checks. The earlier diagnostic build went 4–4 with a feature mismatch and one duplicated starting seed. Its matches are excluded from this score and from training.

This is a separate Warzone 2100 skirmish AI package. Load only one T4 package at a time as they share the t4.js entry point. The tested T4 and its original wins remain in separate archives.

## Native results against BFC Trainer Rox

Warzone 2100 4.7.0, RO_1v1Full_FIX, Medium, T1, full bases, 90 game minutes. T4 started north. BFC started south. The original T4 results use different seeds. Each row reports all games of that build. This comparison cannot establish a general win rate or attribute a result to one change.

| Build | Wins | Losses | Draws | Kills / losses | Buildings destroyed | First power upgrade, median |
|---|---:|---:|---:|---:|---:|---:|
| Original T4 | 4 | 4 | 0 | 1838 / 1745 | 115 | 16:17 (7/8) |
| T4 Command | 3 | 5 | 0 | 1342 / 2309 | 99 | 8:16 (8/8) |

The power-upgrade median includes completed upgrades only. The count in parentheses shows how many games reached it.

| Replay | T4 / BFC | Result | Duration | Power upgrade | First attack | Kills / losses | Buildings destroyed | Needle tanks built |
|---|---|---|---:|---:|---:|---:|---:|---:|
| [1](replays/Game-01.wzrp) | Green / Cyan | Loss | 26:18 | 8:16 | 16:05 | 123 / 332 | 0 | 45 |
| [2](replays/Game-02.wzrp) | Yellow / Pink | Loss | 29:06 | 8:16 | 14:03 | 169 / 426 | 7 | 74 |
| [3](replays/Game-03.wzrp) | Red / Orange | Loss | 26:06 | 8:15 | 16:51 | 102 / 326 | 0 | 44 |
| [4](replays/Game-04.wzrp) | Yellow / Black | Win | 19:39 | 8:14 | 12:46 | 267 / 182 | 25 | 0 |
| [5](replays/Game-05.wzrp) | Grey / Orange | Win | 15:57 | 8:16 | 12:18 | 219 / 126 | 27 | 0 |
| [6](replays/Game-06.wzrp) | Yellow / Orange | Win | 16:24 | 8:16 | 12:08 | 222 / 137 | 40 | 0 |
| [7](replays/Game-07.wzrp) | Cyan / Pink | Loss | 26:18 | 8:16 | 14:21 | 112 / 368 | 0 | 42 |
| [8](replays/Game-08.wzrp) | Cyan / Green | Loss | 29:57 | 8:14 | 16:37 | 128 / 412 | 0 | 84 |

## Decision system

A shared plan updates every 1.5 game seconds. It keeps short-term contact memory, measures the mix of threats, and estimates changes in fighting strength. The research scheduler walks the installed multiplayer prerequisite graph. It weighs power, armour, weapons and production needs. Tank and cyborg factories share the spending budget. They check the enemy weapon mix against the engine’s propulsion modifiers. The two wings now flank as part of the attack. The main force can cover the front, withdraw or renew its push.

The 15-truck opening, defensive line, repair crew, original neural weights and established firing and movement routines were retained. The old one-time strategy choice and independent launch and raid rules were replaced. The original high-level network still influences specialist weapons and follow-on research. The original low-level network influences repairs and attacks. New decisions combine a learned forecast with explicit rules. The new model does not choose every action.

The planner changed its proposed priority 222 times. Completed light cannon counts by first attack were 30, 30, 30, 30, 30, 30, 30, 30 in game order. A change in proposal can still leave the same weapon at the top of the available list. The factories completed 289 Needle tanks and 205 rail cyborgs. Advanced designs that were never produced have only isolated eligibility checks.

The games included 5 withdrawals. Of 276 active fighters beyond the wall at those calls, 252 were seen back at the wall or inside the base. There were 4 follow-up launches. Games won after a withdrawal numbered 1. These counts track original IDs per withdrawal and exclude new production.

## Learning evidence

The new model forecasts the 30-second change in the sum of armed units’ health fractions, including production and repairs. The input contains friendly forces and their recent trend, available power, factories, and visible contacts. It learned from 16,631 snapshots in 81 prior Cannon training games. Archival validation used 4,448 snapshots in 21 different games. Both sets came from earlier training data. The games were mostly losses. The training objective is prediction of future strength. It does not reward imitation of the losing side.

| Data | Mean absolute forecast error | Error assuming no change |
|---|---:|---:|
| Held-out archive | 4.42 | 6.07 |
| New games | 10.21 | 7.47 |

Errors are in full-health unit equivalents. All 6,011 eligible forecast samples from the new games were measured without updating the model. The last 30 seconds of each match have no future label. At sampled decisions the forecast changed 2 launch recommendations and 19 combat recommendations compared with zero predicted change. These are decision comparisons at identical inputs. No alternative match was simulated. A recommendation can be superseded by a safety check before it produces an order.

The average live error was higher than the no-change estimate. The weights stayed frozen. No win can be attributed to the predictor alone.

## What happened at the front

Counts below are total surviving units on each side, including replacements and support units. They come from engine snapshots at the first main attack and 120 seconds later. A dash means the game ended before that observation.

| Game | Outcome | T4 / BFC at launch | T4 / BFC after 120s | Fresh super cyborgs at launch | Power at end |
|---|---|---:|---:|---:|---:|
| 1 | Loss | 150 / 150 | 86 / 110 | 2 | 0 |
| 2 | Loss | 148 / 150 | 90 / 111 | 0 | 0 |
| 3 | Loss | 150 / 150 | 90 / 139 | 1 | 0 |
| 4 | Win | 150 / 150 | 106 / 140 | 0 | 0 |
| 5 | Win | 145 / 150 | 105 / 86 | 0 | 609 |
| 6 | Win | 150 / 150 | 99 / 61 | 0 | 1219 |
| 7 | Loss | 150 / 150 | 84 / 119 | 0 | 0 |
| 8 | Loss | 150 / 150 | 79 / 98 | 0 | 0 |

Win group (3 games). T4 was ahead in units two minutes into the first attack in 2 of 3 observed cases. It ended with zero power in 1 of 3. Needle tanks appeared in 0 of 3. These are associations and can reflect match duration.

Loss group (5 games). T4 was ahead in units two minutes into the first attack in 0 of 5 observed cases. It ended with zero power in 5 of 5. Needle tanks appeared in 5 of 5. These are associations and can reflect match duration.

## First attack decision audit

Replaying the packaged optionsFor function at the actual first attack, disabling the capacity condition would have held 8 of 8 attacks at that instant. Setting the strength forecast to zero changed 0 of the decisions. The capacity rule permits an attack when the bot is within five slots of its unit limit, has the second cannon loader upgrade and has seven healthy assault tanks or super cyborgs combined, subject to the remaining safety and strength checks. It can therefore bypass the normal requirement for a substantial upgraded force. See launch-check.json for all inputs used in this comparison.

All three wins came from attacks launched between 12:08 and 12:46. The five losses started their main attacks between 14:03 and 16:51. In game 4, Yellow fell behind Black, brought all 60 tracked fighters back to the defensive line, then attacked again at 16:29 and won. These observations cannot establish that attacking earlier would have won the other games.

## Which decisions varied

1.5-second planning samples by proposal include screen 4014, replace 1585, balanced 1161, splash 830. The bot still follows an explicit Cannon opening and research priorities. The neural forecast is one input to the later rules. Its weights were fixed before the first match.

| Game | First attack reason | Light cannons built | Twin assault cannons built | Forecast changed launch advice | Forecast changed fight advice | Recycling orders |
|---|---|---:|---:|---:|---:|---:|
| 1 | intercept | 30 | 0 | 0 | 3 | 0 |
| 2 | strike | 30 | 0 | 0 | 6 | 0 |
| 3 | strike | 30 | 0 | 0 | 0 | 0 |
| 4 | strike | 30 | 0 | 0 | 2 | 0 |
| 5 | strike | 30 | 0 | 0 | 0 | 0 |
| 6 | strike | 30 | 0 | 0 | 6 | 0 |
| 7 | strike | 30 | 0 | 2 | 0 | 0 |
| 8 | strike | 30 | 2 | 0 | 2 | 0 |

Weapon counts in this table run up to the first main attack. Recycling counts cover orders logged over the whole game. No recycling credit is added to enemy kills.

## Native production and engineering

All 8 starts reached 15 trucks including starting units and assigned four builders to repairs. The first combat factory order came at or after the engineering release in every match. All five repair centres were observed in 8 games. The logs recorded 208 truck retreats and 95 instances of resumed work. The engine observations recorded 415 units recovering health.

| Weapon | Games researched | Factory orders | Completed | Attack orders |
|---|---:|---:|---:|---:|
| Cannon4AUTOMk1 | 8 | 221 | 221 | 9948 |
| RailGun1Mk1 | 5 | 313 | 289 | 1636 |
| RailGun2Mk1 | 0 | 0 | 0 | 0 |
| RailGun3Mk1 | 0 | 0 | 0 | 0 |
| Laser4-PlasmaCannon | 0 | 0 | 0 | 0 |
| Cannon6TwinAslt | 8 | 332 | 318 | 1958 |
| Cyb-Wpn-Rail1 | 5 | 230 | 205 | 949 |
| Cyb-Hvywpn-RailGunner | 0 | 0 | 0 | 0 |

Attack orders count commands, including retargeting. Kills and losses use the engine score. The production counts cover each complete match.

## Forecast performance during play

| Phase | Samples | Model error | Error assuming no change | Mean predicted change | Mean actual change |
|---|---:|---:|---:|---:|---:|
| Before first attack | 3854 | 11.38 | 5.65 | -4.65 | +4.09 |
| First 120 seconds of attack | 640 | 5.64 | 13.76 | -11.67 | -12.87 |
| Later | 1517 | 9.17 | 9.46 | -0.95 | -2.99 |

Each prediction is grouped by when it was made. The 30-second windows overlap. They measure forecast quality within these matches and are not independent games.

## Verification and scope

The audit checks the actual package, fixture, opponent files, starting positions, replay seeds, hashes, engine scores, research packets, orders, completed builds and model outputs. The armament tests separately exercised ten tank options and seven cyborg options, including deliberately missing components. The test covers this single start, map, ruleset and opponent.

The source archive includes the standalone AI, its decision modules, frozen predictor, training samples, validation split, fixture, source hashes, native logs and replay evidence. Each game folder includes strategic.json for the decisions, evidence.json for orders and completion, and recovery.json for returned unit IDs. The local rebuild and audit scripts use the original workspace, pinned archives, engine and WSL runner.

Tested package SHA-256 4c034c6b73e30f91587fc7f518bcf987b3eddc7277f58673b8531f5d9d2cabe5
