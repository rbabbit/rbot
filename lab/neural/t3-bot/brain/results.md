# t3-bot results

Three new local headless matches against the existing BFC fixture, all losses. The original t3-bot remains in place.

| Game | Package | Game time | Enemy units destroyed | Own units lost | Structures destroyed | Delayed checks |
|---|---|---:|---:|---:|---:|---:|
| 1 | initial | 18m 48s | 7 | 410 | 0 | 554 |
| 2 | candidate | 15m 12s | 66 | 437 | 0 | 548 |
| 3 | candidate | 14m 33s | 86 | 413 | 0 | 517 |

## Comparison

Updated candidate over two games, 152 kills / 850 losses (0.179).
Original t3-bot over five earlier games, 305 kills / 1239 losses (0.246).
These are different matches and small samples. There is no evidence yet to replace the original.

## What changed

The first run favoured movement and lost heavily. I changed the objective to avoid double-counting survival, added an action prior weighted by historical combat results, and fitted the four forecasters to the first match with historical replay. The last two games used the same frozen package. The effects of training and the code change cannot be separated here.

The candidate made the following changes to the action it would otherwise have picked with the same random draw.

| Choice | Forecasts | Changed | Changed and confirmed complete |
|---|---:|---:|---:|
| plan | 143 | 21 | Group preference |
| lab | 100 | 13 | 11 |
| tank | 506 | 76 | 71 |
| borg | 357 | 44 | 38 |

At 168 seconds in game 2 the forecasts switched the factory choice from MG2Mk1 to Rocket-Pod. The factory delivered the rocket vehicle at 187.6 seconds. In game 3 at 13.5 seconds the choice changed in the other direction. The machine gun vehicle arrived at 26.7 seconds. These are observed decisions. They do not establish which weapon was best.

The first trial produced 29,285 accepted movement orders. Repeated orders are counted individually. The candidate used 830 and 4,857 in the later games. It also issued scout and attack commands. Both games recorded native movement, firing, return-to-repair orders, research completions, and vehicle and cyborg deliveries.

In the held-out diagnostics, shuffling actions raised casualty forecast error from 4.77 to 5.41 for plans and from 7.38 to 7.48 for vehicle production. The weapon signal is weak. Many decisions share outcome windows. These are observational forecasts, not estimates of what would have happened had another option been chosen.

See diagnostics.json, metrics.json and results.json under candidate for measurements. Detailed per-match logs and native replays are included in the archive.
