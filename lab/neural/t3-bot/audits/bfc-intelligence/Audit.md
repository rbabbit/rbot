# BFC Trainer Rox in the T3 Battlefield series

## Conclusion

BFC runs a scripted controller with access to global game state. It changes decisions during play but has no persistent learning loop or dedicated decision telemetry in the audited files. The engine records enough to recover research and orders. Internal priorities, discarded options and the reasons for a retreat would require additional instrumentation.

## Identity and evidence

All 1,000 final engine reports identify player 0 as `rbot3.js` and player 1 as `bfc_trainer.js`. The 11 current fixture files match the pinned [opponent checksums](../../opponent-checksums.json). The harness loads the opponent from its fixture. Each saved `bot.wz` contains T3. The replay sample was checked against the SHA-256 digests stored in [series memory](../../battlefield-1000/memory.json).

The separately named `BFC-Native-02.wz` contains an RBot script that writes WZMP1 data. That file is distinct from the BFC opponent in this run.

| Evidence | Coverage | What it records |
|---|---|---|
| [Research completions](research.csv) | All 1,000 games, 72,559 records | Match, side, game time in milliseconds, lab and completed topic from the last extended engine report |
| [Order packet counts](orders-sample.csv) | Ten replays, both sides | Totals by primary order type and alignment to the timer schedule |
| [BFC production requests](production-sample.csv) | The same ten replays, 2,649 requests | Template name and request time. A request alone cannot establish delivery |
| Native engine logs | All games | Scoreboard snapshots, both sides' results, power, casualties and research |
| T3 script logs | All games | T3 observations and choices. Enemy sightings depend on what T3 could see |
| BFC internal decisions | No dedicated file | No record of its own candidate rankings, branch decisions or reasons |

The sample comprises matches 1, 52, 161, 250, 342, 408, 498, 536, 750 and 1000. It includes encounters with structures, timeouts and losses. It is a diagnostic sample, not an estimate of rates across all games.

## What drives BFC

All references below are to the [pinned fixture](C:/llama/install/wz/fixture/multiplay/skirmish). The match used full bases on RO_1v1Full_FIX with both bots at Medium difficulty.

1. **Enemy information.** The state controller reads enemy droids, structures, health, weapons, movement type and reachability. It uses the Warzone APIs without the optional visibility filter for global lists. Local pressure checks still use visible enemies. It can check a specific enemy research result for VTOL technology. There is no evidence of access to the other bot's planned actions.
2. **Map and routes.** It reads starting positions and oil locations. When the opponent changes it orders a friendly unit towards the opponent's base, samples its path after a delay and sends it home. Repair placement uses a fraction of this path. The probe issues real orders and can interrupt another job.
3. **Battle assessment.** It compares army sizes, unit cap usage, health, reach, support distance and the share of flamers, rockets, mortars and indirect weapons. It selects a reachable enemy or structure and uses different thresholds for entering and leaving attack mode.
4. **Execution.** The controller offsets movement using stable droid IDs, adjusts spread by army size, checks crowding, limits stragglers and uses repair, return to base, recycling and patrol orders. Its sensor fire-support branch requires an observing sensor and eligible artillery. It also handles VTOL rearming and repair droids.
5. **Factories.** The default doctrine is rockets. The standalone mortar schema is redirected to rockets. This still allows EMP mortars. Enemy tanks, cyborgs, aircraft and artillery pressure influence the selection of templates, propulsion and support units. The first available weapon in a priority list often determines the resulting design. Budget checks use power after queued costs.
6. **Research.** The controller ranks currently available topics using preset priorities. It changes some priorities after specific technologies unlock. It does not fit these priorities to prior game results.
7. **Construction and team play.** It checks oil occupancy, generator capacity, missing production buildings, labs, modules and unfinished sites. It can rebuild core infrastructure, build support facilities, donate power or trucks to allies, and select a satellite target by nearby object cost. The team and late-game branches are source capabilities. Their presence alone cannot establish use in the 1v1 run.

## Timing and combat results

BFC registers six timers with `500 + index + me` in [bfc_trainer.js](C:/llama/install/wz/fixture/multiplay/skirmish/bfc_trainer.js#L55). Player 1 requests 501 through 506 ms. Warzone 4.7 advances by 100 ms per simulation update and reschedules from the tick when a timer actually runs. All six therefore normally fire on a 600 ms cadence for this slot. The offsets do not spread these six jobs over six distinct ticks.

In the sample all 3,120 BFC structure and research packets aligned with this 600 ms schedule. Of 1,177,955 primary move, patrol, scout and direct attack packets, 1,176,106 aligned. Replay time uses game time messages with a 2 ms origin. Packet timing includes engine behaviour and is not a trace of every callback.

| Primary order packets | BFC | T3 |
|---|---:|---:|
| Move | 920,610 | 54,088 |
| Patrol | 257,345 | 0 |
| Explicit attack | 0 | 27,567 |
| Scout | 0 | 23,527 |
| Return for repairs | 12,042 | 1,797 |
| Fire support | 0 | 0 |

Warzone can engage enemies while following other orders. These are network messages, which can group several units. They do not measure shots, kills or distinct decisions. BFC requested 25 sensor builds in the sample. No explicit fire-support packet was found. No isolated speed comparison has been run.

## Research evidence

| Topic | BFC games completed | T3 games completed | BFC median time | T3 median time |
|---|---:|---:|---:|---:|
| Research upgrade 3 | 1,000 | 398 | 210.1 s | 209.5 s |
| Research upgrade 4 | 1,000 | 313 | 344.3 s | 421.7 s |
| Light anti-tank rocket research | 1,000 | 577 | 310.9 s | 542.5 s |
| Vehicle body 02 | 1,000 | 237 | 403.3 s | 620.8 s |
| Missile 2A-T | 72 | 0 | 1,235.5 s | — |

Medians cover games that reached that topic. They cannot establish which technology caused a win.

## Issues to avoid transferring

- The attack condition requires more than 40% healthy cyborgs. With no cyborgs, the test is zero greater than zero and the state falls back to defence.
- The enemy selection loop uses the previous enemy for part of the score instead of the candidate being evaluated. This matters in multi-opponent games.
- The target refresh check uses a timestamp initialised to zero that is never advanced. After the opening five seconds it can recalculate every state tick.
- The base range estimate uses standard weapon stats and adds one to the denominator. It should not be treated as the exact upgraded range of each unit.
- The fallback for unlisted research topics returns a string where the ranking helper expects a number. This can leave choices unranked.
- The chat handler can change doctrine or toggle control. Do not copy that into an autonomous learner.

## How to compare T3 with BFC

Keep the original BFC opponent pinned. Record the information mode in each run. Full-map engine access allows training under the same visibility rules as BFC. Keep a separate visible-only evaluation to understand how much the extra information contributes. Use a single 500 ms timer for the requested T3 cadence. Preserve time-based learning horizons and avoid tripling production or experience counts when a unit is still executing its previous order.

For attribution, compare the current baseline, 500 ms alone, full information alone and both together under matched starting conditions. Track structure contacts and damage, target persistence, time to first shot, research timings and wins. A separate instrumented BFC copy could log its target, force ratios, order reason and research choice. Never mix instrumented and original opponent results without identifying them.

## Source references

- [State and combat](C:/llama/install/wz/fixture/multiplay/skirmish/bfc_trainer/dumbTank.js#L72), [range helpers](C:/llama/install/wz/fixture/multiplay/skirmish/bfc_trainer/LIB.js#L272), [factory decisions](C:/llama/install/wz/fixture/multiplay/skirmish/bfc_trainer/dumbProduction.js#L71), [research](C:/llama/install/wz/fixture/multiplay/skirmish/bfc_trainer/dumbResearch.js#L105), [construction](C:/llama/install/wz/fixture/multiplay/skirmish/bfc_trainer/dumbTruck.js#L154), [team support](C:/llama/install/wz/fixture/multiplay/skirmish/bfc_trainer/dumbComm.js).
- [Warzone visibility defaults](C:/timerApp/DumbBot-EngineReview/warzone2100-4.7.0/src/wzapi.cpp#L1033), [timer scheduling](C:/timerApp/DumbBot-EngineReview/warzone2100-4.7.0/src/qtscript.cpp#L487), [game time](C:/timerApp/DumbBot-EngineReview/warzone2100-4.7.0/lib/gamelib/gtime.h#L36), [order encoding](C:/timerApp/DumbBot-EngineReview/warzone2100-4.7.0/src/multibot.cpp#L471), [replay reader](C:/timerApp/DumbBot-EngineReview/warzone2100-4.7.0/lib/netplay/netreplay.cpp#L431).
- [Match runner](C:/timerApp/warzone-neural/external_runner.py#L46) saves the replay and T3's script log. BFC has a few debug and chat hooks. No active structured log writer or cross-game training store was found in its scripts.
