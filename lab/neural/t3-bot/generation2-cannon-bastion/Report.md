# T3 Cannon vs BFC Trainer Rox

T3 won games 5, 7 and 8. The revised version, Bastion, won three of its nine games. Game 1 used Crown and is counted as a loss. No match was dropped or rerun. The comparison uses different seeds from the previous ten matches.

| Build | Wins | Losses | Kills | Units lost | Kills per loss | Enemy structures destroyed |
|---|---:|---:|---:|---:|---:|---:|
| Trucks v2 baseline | 0 | 10 | 1317 | 3563 | 0.37 | 0 |
| Crown, game 1 | 0 | 1 | 106 | 167 | 0.635 | 0 |
| Bastion, games 2–10 | 3 | 6 | 1830 | 2140 | 0.855 | 95 |
| All requested games | 3 | 7 | 1936 | 2307 | 0.839 | 95 |

## Match evidence

Native Warzone 2100 4.7.0, RO_1v1Full_FIX, T1, full bases, Medium, 90 game minutes. T3 starts north, BFC south. The runner checked both script names, the fixture and package hashes, order packets, 500 ms decision logs, distinct seeds and final engine scores. The same original BFC Trainer script and modules played all ten.

| Game | T3 / BFC | Result | Time | Kills | Lost | Structures destroyed | Units healed | First main push |
|---|---|---|---:|---:|---:|---:|---:|---:|
| [1](replays/Game-01.wzrp) | Black / Blue | Loss | 14:30 | 106 | 167 | 0 | 36 | None |
| [2](replays/Game-02.wzrp) | Orange / Black | Loss | 21:12 | 180 | 288 | 0 | 43 | 10:49.5 |
| [3](replays/Game-03.wzrp) | Grey / Cyan | Loss | 19:42 | 160 | 269 | 0 | 36 | 10:26.5 |
| [4](replays/Game-04.wzrp) | Black / Cyan | Loss | 21:24 | 201 | 292 | 0 | 43 | 10:32.5 |
| [5](replays/Game-05.wzrp) | Blue / Pink | Win | 16:39 | 258 | 153 | 36 | 44 | 10:58.5 |
| [6](replays/Game-06.wzrp) | Cyan / Black | Loss | 19:39 | 183 | 263 | 0 | 33 | 9:49.5 |
| [7](replays/Game-07.wzrp) | Cyan / Purple | Win | 17:06 | 216 | 145 | 35 | 52 | 13:38.5 |
| [8](replays/Game-08.wzrp) | Grey / Orange | Win | 16:36 | 234 | 148 | 24 | 55 | 12:50.0 |
| [9](replays/Game-09.wzrp) | Yellow / Blue | Loss | 21:39 | 203 | 288 | 0 | 47 | 10:53.0 |
| [10](replays/Game-10.wzrp) | Purple / Yellow | Loss | 21:45 | 195 | 294 | 0 | 43 | 10:34.0 |

## What changed and what happened

- The old package omitted the rail and plasma branches and checked itself against a shortened equipment list. The new check compares designs with original BFC Cannon and the installed multiplayer data. It rejected five isolated omissions. Separate mocked factory checks reached all ten vehicle weapons and seven cyborg choices. These checks demonstrate code paths only.
- Both builds keep the T3 decision network, constructors and replay logging. They adapt the column combat controller from the local RBot Cannon CounterRox source, including flanking, repair queues, targeting structures and coordinated pushes. The defence now spans 29 cells with two three-tile gates. The old line spanned 15.
- In game 1 the main guard held indefinitely and the first combat order came at 2:07.5. Games 2–10 scheduled the most expensive builds first once 15 constructors were built or queued. Combat production started at 1:38.5 after the line was complete. The revised version also matched cyborg numbers to threats, permitted counterattacks before repeating guard orders and reopened safer work sites after bombardment.
- All ten games reached 15 trucks and built five repair centres with four assigned trucks. The audit counted 432 units gaining health beside completed centres, counting each ID once per game and excluding automatic and mobile repairs. The audit traced 122 retreats through shelter, a later order and completed work. It counted 230 post-opening rebuilds on the line.
- Factory logs show 1432 Cobra tanks on half-tracks and 215 Twin Assault Cannons. The earlier Viper/Leopard restriction is gone. All tanks in this run used Cobra. Heavier hulls and tracks remain unproven in matches.
- Game 5 is the clearest win. Blue T3 sent a flanking group at 5:24 and committed its main force at 10:58. Pink BFC lost 36 structures. T3 won at 16:39.

## Limits and remaining defects

- Needle research finished in four games, all after 20 minutes. There were 21 vehicle orders but only one completed Needle tank. In game 10 it left the factory at 21:08.9. Unit 162021 received a replay-confirmed attack order on 161381 at 21:09.0. This verifies the order only. Four Needle cyborgs finished across the series. No Rail Gun, Gauss or Plasma tanks finished. The wins came before Needle.
- In all six Bastion losses the attack stalled before destroying a single structure. Compare games 5 and 10. The six unsuccessful main pushes began from 9:49 to 10:53. The three winning pushes began from 10:58 to 13:38. That association is worth checking against enemy strength and reinforcement timing. The sample cannot establish a fixed launch time.
- The old field model treated disappearing enemies as kills. That path is disabled in these builds. All scores use the Warzone engine. The field construction planner now uses live availability and safety checks. The archive preserves the previous model separately. 84 additional field builds reached confirmed completion.
- The network was refitted on four historical teacher traces with all 56 strategic and 59 tactical inputs and balanced sampling. The ten new games were excluded from training. Strategic counts were [174, 162, 50] for anti-armour, siege and combined. Tactical counts were [16141, 15, 6668] for move, patrol and withdraw. The patrol class requests in-range fire when the safety checks pass. The tactical output changed 18 logged actions. None of those overrides occurred in the three wins. The controller still relies heavily on scripted decisions. This run does not isolate a learning benefit.
- The same north start, one map and one opponent limit the comparison. A mocked blocked site, builder replacement and factory recovery check passed. Other starts, live factory recovery and unusual prerequisite availability remain unverified.
- The v2 high-level model chose combined in every observed decision and the tactical model always chose move. The new outputs vary. The class labels come from a rocket teacher. They are proxies for intent, and local combat rules still determine whether to act on them.

## Reproduction and files

Open the replays with the Warzone 2100 4.7 replay viewer. Replays.zip contains the map and all ten replays. Source-and-logs.zip includes both packages, code, training inputs, the opponent fixture and native logs. The installed game, Python environment and WSL runtime are external. games.csv uses seconds for match duration and milliseconds for opening events.

- Bastion SHA-256 `3ee3e6fd3bea90695a06841a11998ddf7a29170c9754a0b184274f5a196582bc`
- Crown SHA-256 `11ad1e633377d3e3a0e694686794ed6c17ec39c97ee90e0e074d641a0ff165bc`
- BFC main script SHA-256 `d11a678a63e3fe4902adc76ebee0905c86d2f7091ef76f3c2386fd292ab87380`
