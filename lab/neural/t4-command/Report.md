# T4 Command

Diagnostic run only. Training used home X instead of home Y for one of 12 forecast inputs. Games 1 and 2 also shared seed 897056853. All eight results are shown for transparency. This package is superseded and excluded from the corrected benchmark.

This is a separate Warzone 2100 skirmish AI package. Load only one T4 package at a time as they share the t4.js entry point. The tested T4 and its original wins remain in separate archives.

## Native results against BFC Trainer Rox

Warzone 2100 4.7.0, RO_1v1Full_FIX, Medium, T1, full bases, 90 game minutes. T4 started north. BFC started south. The original T4 results use different seeds. Each row reports all games of that build. This comparison cannot establish a general win rate or attribute a result to one change.

| Build | Wins | Losses | Draws | Kills / losses | Buildings destroyed | First power upgrade, median |
|---|---:|---:|---:|---:|---:|---:|
| Original T4 | 4 | 4 | 0 | 1838 / 1745 | 115 | 16:17 (7/8) |
| T4 Command | 4 | 4 | 0 | 1391 / 1980 | 113 | 8:16 (8/8) |

The power-upgrade median includes completed upgrades only. The count in parentheses shows how many games reached it.

| Replay | T4 / BFC | Result | Duration | Power upgrade | First attack | Kills / losses | Buildings destroyed | Needle tanks built |
|---|---|---|---:|---:|---:|---:|---:|---:|
| [1](replays/Game-01.wzrp) | Red / Blue | Loss | 26:33 | 8:14 | 15:57 | 119 / 337 | 0 | 49 |
| [2](replays/Game-02.wzrp) | Red / Blue | Win | 18:18 | 8:14 | 14:53 | 191 / 126 | 28 | 0 |
| [3](replays/Game-03.wzrp) | Grey / Red | Win | 15:09 | 8:16 | 12:02 | 222 / 99 | 28 | 0 |
| [4](replays/Game-04.wzrp) | Red / Orange | Win | 20:42 | 8:16 | 12:15 | 301 / 254 | 35 | 0 |
| [5](replays/Game-05.wzrp) | Cyan / Orange | Loss | 27:21 | 8:16 | 16:32 | 103 / 334 | 0 | 56 |
| [6](replays/Game-06.wzrp) | Blue / Cyan | Loss | 25:00 | 8:16 | 16:27 | 105 / 319 | 0 | 32 |
| [7](replays/Game-07.wzrp) | Black / Yellow | Win | 15:45 | 8:16 | 12:23 | 226 / 120 | 22 | 0 |
| [8](replays/Game-08.wzrp) | Grey / Pink | Loss | 28:21 | 8:16 | 16:05 | 124 / 391 | 0 | 66 |

## Decision system

A shared plan updates every 1.5 game seconds. It keeps short-term contact memory, measures the mix of threats, and estimates changes in fighting strength. The research scheduler walks the installed multiplayer prerequisite graph. It weighs power, armour, weapons and production needs. Tank and cyborg factories share the spending budget. They check the enemy weapon mix against the engine’s propulsion modifiers. The two wings now flank as part of the attack. The main force can cover the front, withdraw or renew its push.

The 15-truck opening, defensive line, repair crew, original neural weights and established firing and movement routines were retained. The old one-time strategy choice and independent launch and raid rules were replaced. The original high-level network still influences specialist weapons and follow-on research. The original low-level network influences repairs and attacks. New decisions combine a learned forecast with explicit rules. The new model does not choose every action.

The planner changed its proposed priority 130 times. Completed light cannon counts by first attack were 30, 30, 30, 30, 30, 30, 30, 30 in game order. A change in proposal can still leave the same weapon at the top of the available list. The factories completed 203 Needle tanks and 124 rail cyborgs. Advanced designs that were never produced have only isolated eligibility checks.

The games included 4 withdrawals. Of 215 active fighters beyond the wall at those calls, 195 were seen back at the wall or inside the base. There were 2 follow-up launches. Games won after a withdrawal numbered 1. These counts track original IDs per withdrawal and exclude new production.

## Learning evidence

The new model forecasts the 30-second change in the sum of armed units’ health fractions, including production and repairs. The input contains friendly forces and their recent trend, available power, factories, and visible contacts. It learned from 16,631 snapshots in 81 prior Cannon training games. Archival validation used 4,448 snapshots in 21 different games. Both sets came from earlier training data. The games were mostly losses. The training objective is prediction of future strength. It does not reward imitation of the losing side.

| Data | Mean absolute forecast error | Error assuming no change |
|---|---:|---:|
| Held-out archive | 4.41 | 6.07 |
| New games | 9.52 | 7.26 |

Errors are in full-health unit equivalents. All 5,810 eligible forecast samples from the new games were measured without updating the model. The last 30 seconds of each match have no future label. At sampled decisions the forecast changed 0 launch recommendations and 8 combat recommendations compared with zero predicted change. These are decision comparisons at identical inputs. No alternative match was simulated. A recommendation can be superseded by a safety check before it produces an order.

The average live error was higher than the no-change estimate. The weights stayed frozen. No win can be attributed to the predictor alone.

## What happened at the front

Counts below are total surviving units on each side, including replacements and support units. They come from engine snapshots at the first main attack and 120 seconds later. A dash means the game ended before that observation.

| Game | Outcome | T4 / BFC at launch | T4 / BFC after 120s | Fresh super cyborgs at launch | Power at end |
|---|---|---:|---:|---:|---:|
| 1 | Loss | 150 / 150 | 82 / 107 | 3 | 0 |
| 2 | Win | 145 / 150 | 101 / 62 | 0 | 7275 |
| 3 | Win | 150 / 150 | 126 / 32 | 0 | 141 |
| 4 | Win | 150 / 148 | 96 / 110 | 0 | 299 |
| 5 | Loss | 150 / 150 | 84 / 103 | 2 | 0 |
| 6 | Loss | 150 / 150 | 93 / 120 | 0 | 0 |
| 7 | Win | 150 / 150 | 115 / 83 | 0 | 235 |
| 8 | Loss | 150 / 150 | 94 / 119 | 2 | 0 |

Win group (4 games). T4 was ahead in units two minutes into the first attack in 3 of 4 observed cases. It ended with zero power in 0 games. Needle tanks appeared in 0 games. These are associations and can reflect match duration.

Loss group (4 games). T4 was ahead in units two minutes into the first attack in 0 of 4 observed cases. It ended with zero power in 4 games. Needle tanks appeared in 4 games. These are associations and can reflect match duration.

## Native production and engineering

All 8 starts reached 15 trucks including starting units and assigned four builders to repairs. The first combat factory order came at or after the engineering release in every match. All five repair centres were observed in 8 games. The logs recorded 190 truck retreats and 88 instances of resumed work. The engine observations recorded 418 units recovering health.

| Weapon | Games researched | Factory orders | Completed | Attack orders |
|---|---:|---:|---:|---:|
| Cannon4AUTOMk1 | 8 | 242 | 242 | 11445 |
| RailGun1Mk1 | 5 | 219 | 203 | 2533 |
| RailGun2Mk1 | 0 | 0 | 0 | 0 |
| RailGun3Mk1 | 0 | 0 | 0 | 0 |
| Laser4-PlasmaCannon | 0 | 0 | 0 | 0 |
| Cannon6TwinAslt | 8 | 293 | 275 | 2083 |
| Cyb-Wpn-Rail1 | 5 | 144 | 124 | 743 |
| Cyb-Hvywpn-RailGunner | 0 | 0 | 0 | 0 |

Attack orders count commands, including retargeting. Kills and losses use the engine score. The production counts cover each complete match.

## Forecast performance during play

| Phase | Samples | Model error | Error assuming no change | Mean predicted change | Mean actual change |
|---|---:|---:|---:|---:|---:|
| Before first attack | 3911 | 9.43 | 5.70 | -2.86 | +4.09 |
| First 120 seconds of attack | 640 | 8.13 | 12.92 | -9.50 | -11.62 |
| Later | 1259 | 10.50 | 9.26 | +3.73 | -3.10 |

Each prediction is grouped by when it was made. The 30-second windows overlap. They measure forecast quality within these matches and are not independent games.

## Verification and scope

The audit checks the actual package, fixture, opponent files, starting positions, replay seeds and hashes, engine scores, research packets, orders, completed builds and model outputs. The armament tests separately exercised ten tank options and seven cyborg options, including deliberately missing components. The test covers this single start, map, ruleset and opponent.

The source archive includes the standalone AI, its decision modules, frozen predictor, training samples, validation split, fixture, source hashes, native logs and replay evidence. Each game folder includes strategic.json for the decisions, evidence.json for orders and completion, and recovery.json for returned unit IDs. The local rebuild and audit scripts use the original workspace, pinned archives, engine and WSL runner.

Tested package SHA-256 ba75f6bd592be631a654f773833caf28ef1fb283ab6535c54615be1bf97fc8a8
