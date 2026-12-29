# T3 Cannon vs BFC Trainer Rox

**All ten games** — 0 W / 10 L / 0 D. **Held-out games** — 0 W / 2 L / 0 D.

Warzone 2100 4.7.0 ran 10 distinct starting seeds on RO_1v1Full_FIX. T3 started at the north end in slot 0. The original BFC Trainer Rox started at the south end in slot 1. All games used Medium difficulty, full bases, tech level 1, repairs and a 90-minute limit. Both bots had full-map information.

| Game | T3 vs Rox | Result | Duration | Kills / losses | Enemy buildings destroyed | Walls | Cannon defences | Healed | Hold time |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | Blue vs Cyan | Loss | 21m 21s | 177 / 326 | 0 | 15 | 7 | 133 | 43.7% |
| 2 | Cyan vs Yellow | Loss | 25m 33s | 104 / 344 | 0 | 20 | 10 | 106 | 55.6% |
| 3 | Yellow vs Pink | Loss | 23m 21s | 136 / 341 | 0 | 14 | 10 | 142 | 52.9% |
| 4 | Purple vs Black | Loss | 23m 12s | 135 / 335 | 0 | 17 | 13 | 110 | 59.8% |
| 5 | Grey vs Blue | Loss | 22m 30s | 170 / 335 | 0 | 12 | 13 | 117 | 47.4% |
| 6 | Grey vs Green | Loss | 20m 36s | 187 / 302 | 0 | 13 | 9 | 123 | 46.6% |
| 7 | Green vs Cyan | Loss | 25m 36s | 121 / 343 | 0 | 20 | 18 | 91 | 48.2% |
| 8 | Yellow vs Blue | Loss | 24m 06s | 108 / 348 | 0 | 16 | 10 | 112 | 48.4% |
| 9 | Orange vs Yellow | Loss | 27m 06s | 116 / 382 | 0 | 14 | 19 | 48 | 65.2% |
| 10 | Pink vs Cyan | Loss | 31m 09s | 111 / 406 | 0 | 33 | 17 | 59 | 59.3% |

## Did the bot wait for stronger units?

The table compares decisions before and after T3 first produced both a Twin Assault Cannon tank and a heavy cyborg in that match. This is an analysis of build events. No condition required T3 to wait for either unit.

| Game | First advance | Both types produced | Time holding before | Time holding after | Stance changes |
|---:|---:|---:|---:|---:|---:|
| 1 | 0m 20s | 14m 21s | 41.8% | 47.6% | 35 |
| 2 | 0m 00s | 14m 26s | 43.9% | 70.9% | 43 |
| 3 | 0m 00s | 14m 30s | 43.7% | 68.0% | 33 |
| 4 | 0m 00s | 15m 39s | 53.2% | 73.5% | 33 |
| 5 | 0m 00s | 15m 20s | 52.2% | 37.1% | 32 |
| 6 | 0m 20s | 15m 24s | 49.8% | 37.2% | 38 |
| 7 | 0m 00s | 14m 10s | 55.3% | 39.4% | 36 |
| 8 | 0m 20s | 16m 08s | 49.6% | 46.0% | 35 |
| 9 | 0m 40s | 14m 07s | 71.7% | 58.2% | 31 |
| 10 | 0m 40s | 14m 02s | 81.0% | 41.6% | 36 |

A stance is a group instruction sampled every half second. The first advance may precede the first combat unit. Units can still withdraw for repair. Buildings count only after completion. The healing count includes a unit once per match if its health rose at least one percentage point beside a finished centre over 500 ms without mobile or automatic repair.

## How decisions were made

T3 retained the cannon build, repair research and existing neural weights. Two new contextual bandits chose a stance and an investment every 20 seconds. They could hold or advance and could save power, add a wall, place a cannon defence or request defence research. Observations included force strength, damage, enemy composition, current weapons, power, positioning and existing defences.

Games 1–8 allowed exploration and updated the decisions from real exchanges, force changes, damage to buildings and movement. After each training batch the model was refitted from those observations and the final result. Games 9–10 used one frozen model without exploration, updates or training feedback. Their replay hashes are absent from training.

The two decisions are learned. The available actions, 20-second cadence, rewards, tower selection, legal site checks, targeting, repair and unit movement still use designed rules. The test does not measure generalisation to other maps. Two held-out games are too few to establish an improvement.

## Verification

The checks compared replay build orders with native structure IDs and completion states, reproduced the logged action scores and verified stance activation against the 500 ms control loop. The CSV records per-game seed, model hash, replay hash, completed units and decisions.

Evaluated bot SHA-256 is 85a76bc424c654e675fb229d96061d3d7b1a98a8cbb4e67d9ff7735e8eb50048.
