# T3 Cannon with repairs vs BFC Trainer Rox

**0 wins, 10 losses, 0 draws.** The ten games used 9 distinct starting seeds. T3 was Player in the north. The original BFC Trainer Rox started in the south.

Warzone 2100 4.7.0 ran RO_1v1Full_FIX on Medium with full bases, tech level 1 and a 90-minute game clock limit. Both bots used their normal full-map information. T3 made decisions every 500 ms. The model stayed frozen and all ten results were excluded from training.

| Game | T3 vs BFC | Result | Duration | Units killed / lost | Enemy structures destroyed | Peak centres | Units healed | With return order |
|---:|---|---|---|---:|---:|---:|---:|---:|
| 1 | Purple vs Green | Loss | 22m 54s | 130 / 333 | 0 | 5 | 150 | 100 |
| 2 | Green vs Red | Loss | 23m 21s | 147 / 356 | 0 | 5 | 148 | 101 |
| 3 | Green vs Red | Loss | 22m 30s | 168 / 334 | 0 | 5 | 152 | 102 |
| 4 | Grey vs Orange | Loss | 21m 45s | 188 / 321 | 0 | 5 | 145 | 95 |
| 5 | Purple vs Red | Loss | 22m 48s | 160 / 333 | 0 | 5 | 142 | 113 |
| 6 | Orange vs Blue | Loss | 22m 15s | 189 / 331 | 0 | 5 | 150 | 105 |
| 7 | Pink vs Yellow | Loss | 22m 03s | 174 / 327 | 0 | 5 | 133 | 88 |
| 8 | Yellow vs Purple | Loss | 23m 09s | 221 / 343 | 0 | 5 | 147 | 100 |
| 9 | Black vs Cyan | Loss | 22m 51s | 201 / 332 | 0 | 5 | 142 | 94 |
| 10 | Cyan vs Red | Loss | 26m 51s | 183 / 380 | 0 | 5 | 154 | 99 |

Games 2, 3 shared a seed. Each replay has a distinct checksum.

T3 destroyed 1,761 units and lost 3,390. It destroyed 0 enemy structures. T3 built 2,034 cannon tanks and 1,335 cannon cyborgs.

The neural strategy chose combined arms 465 times in 465 decisions. The tactical network preferred moving on 27,654 of 27,654 decisions. These are the network preferences before the scripted combat and repair rules took effect.

## Repair evidence

T3 completed 50 repair centres. The first centre finished at 1m 52s in every game.

Across the ten games 1,463 distinct combat units gained health beside a completed repair centre. Of those, 997 had an explicit return-for-repair order during an observed gain. Each unit counts once per game, even if it visited several centres.

These are conservative counts. A unit had to gain at least one percentage point of health over consecutive half-second samples within two tiles of the same completed centre. The counts exclude periods with a mobile repair droid or with automatic repair researched. Nearby units can receive repairs without an explicit order.

The replay packets confirm research, construction and return orders. The native bot logs supply completed building IDs, positions, unit IDs and health. Where ranges overlap, the nearest centre is a reference point and the specific centre responsible is uncertain. The source archive contains the analyses and the raw game logs.

## What changed

The cannon converter now removes only weapon priorities. It preserves the original repair research entry and promotes the facility and its prerequisites ahead of later cannon upgrades. Trucks use normal construction rules. No units, research, extra power or centres were granted. The previous cannon build and the rocket build remain separate.

These games test the corrected configuration on one map from one starting position. The previous single game without centres used another seed, so it cannot establish the size of a repair effect.

Bot SHA-256 is 4467728c70de2e94be25fc5f41fca98a26549d963ba0d1c78d4e225a71135b03.
