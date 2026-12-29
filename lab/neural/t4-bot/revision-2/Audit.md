# T4 vs BFC Trainer Rox

Warzone 2100 4.7.0 on RO_1v1Full_FIX, full bases, T1, Medium. The cannon bot started north and BFC started south. The match limit was 90 game minutes. All three sets used different seeds. The samples are small and do not establish a lasting win rate.

| Bot | Won | Lost | Drawn | Units killed | Units lost | Kills per loss | Enemy structures destroyed |
|---|---:|---:|---:|---:|---:|---:|---:|
| T3 Bastion | 3 | 6 | 0 | 1830 | 2140 | 0.855 | 95 |
| T4 first build | 4 | 4 | 0 | 1838 | 1745 | 1.053 | 115 |
| T4 revision 2 | 3 | 5 | 0 | 1679 | 1946 | 0.863 | 103 |

Keep the [first T4](../T4.wz) as the best observed result, with the visibility issue described below. The [second T4](T4.wz) fixes that issue and is a separate candidate. Use only one at a time. Both use the same in-game name. One win separates them, with different seeds. The results do not establish which is stronger over time.

The [three original wins](../Original-Wins.zip) are separately archived. [T4 game 3](../replays/Game-03.wzrp) shows the fastest win in the first batch. Purple T4 played orange BFC.

## What distinguished the three T3 wins

All nine games used the exact Bastion package. Game 1 in the previous series used a different build, Crown, and is excluded here. All nine produced 15 trucks, a 29-tile line with six gate tiles and five repair centres. The defence was ready at 1:38.5 and all five centres at 2:26.5. These features were present in every loss too.

| T3 game | Result | Push | Assault Cannon tanks completed by launch | Units at +120 s, T3 / BFC | Units at +180 s, T3 / BFC | BFC structures destroyed |
|---|---|---:|---:|---:|---:|---:|
| 2 | Loss | 10:49 | 0 | 77 / 130 | 57 / 100 | 0 |
| 3 | Loss | 10:26 | 0 | 82 / 134 | 63 / 125 | 0 |
| 4 | Loss | 10:32 | 0 | 89 / 133 | 65 / 91 | 0 |
| 5 | Win | 10:58 | 0 | 79 / 125 | 79 / 70 | 36 |
| 6 | Loss | 9:49 | 0 | 89 / 137 | 46 / 130 | 0 |
| 7 | Win | 13:38 | 21 | 88 / 55 | 80 / 1 | 35 |
| 8 | Win | 12:50 | 15 | 85 / 81 | 75 / 11 | 24 |
| 9 | Loss | 10:53 | 0 | 77 / 131 | 59 / 97 | 0 |
| 10 | Loss | 10:34 | 0 | 79 / 133 | 65 / 114 | 0 |

- Game 5 turned around during the third minute of the push. Blue T3 held at 79 units while pink BFC fell from 125 to 70. T3 destroyed 36 buildings. It had launched before Assault Cannon tanks came off the line, so waiting longer was not essential in every win.
- Games 7 and 8 launched after the APFSDS Mk3 damage upgrade and Autoloader Mk2 were complete. They had already produced 21 and 15 Assault Cannon tanks. Their attacks broke the opposing army fastest. The six losses all launched before both upgrades and before an Assault Cannon tank had finished.
- Three minutes after the push, T3 led in unit count in every win and trailed in every loss. The counts include constructors and support units. They describe the outcome of an engagement. The bot cannot use the future counts to decide when to launch.
- All three wins came before Needle Gun research finished. None recorded a tactical neural override. The results do not establish that learning, repairs or any individual upgrade caused the wins.

## Changes and comparison

T4 has its own manifest and t4.js entry point. It keeps the original network weights, opening, factory-side repair crew, defensive line, column movement, flanking and unit designs. The original T3 package and winning replays remain byte-for-byte copies. No match here updated the network.

The earlier guard could launch on numbers while weapons were still upgrading. The original northern rocket response also skipped the regroup routine when the movement network was inactive. T4 watches the condition of the force in contact, gives retreating units a gate route, and lets the army assemble for a second attack. Any idle lab can now pick up Needle when its prerequisites are complete. The old production limit no longer blocks rail designs just because the cyborg target is unmet.

All eight first-build launches used a shortcut that mistook a small visible group for a weak enemy. Revision 2 removed it. The revised decision rejected all eight recorded early states in an isolated test. It checks completed upgrades, the healthy force, its weapon mix and threats near the gates. A recovery push uses a separate threshold for reassembled units. The fallback for a stalled research path requires sustained unit-cap pressure.

## T4 first build matches

| Game | T4 / BFC | Result | Time | First push | Launch decision | Regroups | Kills / losses | Buildings destroyed | Needle tanks completed |
|---|---|---|---:|---:|---|---:|---:|---:|---:|
| [1](../replays/Game-01.wzrp) | Yellow / Green | Win | 16:09 | 11:57 | exposed | 0 | 250 / 139 | 26 | 0 |
| [2](../replays/Game-02.wzrp) | Purple / Red | Loss | 22:36 | 11:50 | exposed | 1 | 179 / 298 | 0 | 7 |
| [3](../replays/Game-03.wzrp) | Purple / Orange | Win | 15:39 | 11:50 | exposed | 0 | 252 / 119 | 33 | 0 |
| [4](../replays/Game-04.wzrp) | Black / Purple | Win | 15:54 | 11:57 | exposed | 0 | 246 / 131 | 25 | 0 |
| [5](../replays/Game-05.wzrp) | Orange / Pink | Loss | 22:30 | 12:00 | exposed | 1 | 194 / 292 | 0 | 3 |
| [6](../replays/Game-06.wzrp) | Orange / Cyan | Loss | 23:21 | 11:59 | exposed | 1 | 237 / 312 | 0 | 14 |
| [7](../replays/Game-07.wzrp) | Pink / Grey | Win | 16:30 | 11:58 | exposed | 0 | 262 / 144 | 31 | 0 |
| [8](../replays/Game-08.wzrp) | Cyan / Green | Loss | 23:15 | 12:00 | exposed | 1 | 218 / 310 | 0 | 13 |

## T4 revision 2 matches

| Game | T4 / BFC | Result | Time | First push | Launch decision | Regroups | Kills / losses | Buildings destroyed | Needle tanks completed |
|---|---|---|---:|---:|---|---:|---:|---:|---:|
| [1](replays/Game-01.wzrp) | Grey / Purple | Loss | 23:03 | 13:25 | formed | 1 | 183 / 303 | 0 | 10 |
| [2](replays/Game-02.wzrp) | Blue / Red | Win | 16:33 | 12:32 | saturated | 0 | 222 / 135 | 25 | 0 |
| [3](replays/Game-03.wzrp) | Grey / Blue | Loss | 23:27 | 12:44 | formed | 0 | 205 / 311 | 0 | 15 |
| [4](replays/Game-04.wzrp) | Purple / Blue | Win | 16:27 | 12:44 | formed | 0 | 243 / 139 | 34 | 0 |
| [5](replays/Game-05.wzrp) | Purple / Orange | Loss | 21:54 | 10:48 | saturated | 1 | 210 / 297 | 0 | 6 |
| [6](replays/Game-06.wzrp) | Yellow / Red | Win | 16:33 | 12:06 | saturated | 0 | 230 / 126 | 44 | 0 |
| [7](replays/Game-07.wzrp) | Blue / Pink | Loss | 24:48 | 18:34 | veteran | 1 | 156 / 320 | 0 | 28 |
| [8](replays/Game-08.wzrp) | Cyan / Green | Loss | 23:27 | 12:43 | formed | 1 | 230 / 315 | 0 | 15 |

## Research, repairs and recovery

| Build | Games with Needle researched | Needle tank orders | Needle tanks completed | Needle cyborgs completed | Units healed | Regroups / rallies |
|---|---:|---:|---:|---:|---:|---:|
| T3 Bastion | 4 of 9 | 21 | 1 | 4 | 396 | 0 / 0 |
| T4 first build | 4 of 8 | 57 | 37 | 38 | 503 | 4 / 4 |
| T4 revision 2 | 5 of 8 | 99 | 74 | 66 | 518 | 4 / 4 |

Healing counts each unit once per game when its health rose between consecutive snapshots within two tiles of the same completed repair centre. The check excludes automatic and mobile repairs. A rally means the bot reached its regroup condition. It does not prove the follow-up attack succeeded.

## Where recovery still fails

Across both T4 builds, all eight regrouping games ended in losses with zero enemy buildings destroyed. Only game 8 of revision 2 launched a second attack. In the other three revision 2 rallies, the highest observed counts of healthy fighters were 49, 33 and 51. Each was below the 60 needed for a second attack. The retreat order works, but the bot rarely rebuilds enough strength to come back. A retreat was triggered by trouble in the first place, so these matches cannot show whether retreating caused a loss.

T4 completed more Needle tanks. That did not turn the late games into wins. All seven T4 victories finished before Needle research completed.

## Evidence and scope

The checks compare replay orders, native builds, research completion, individual repair observations and final engine scores. They verify the map, player slots, opponent checksums, package, distinct seeds and decision probabilities. Synthetic eligibility tests cover ten tank weapons and seven cyborg choices. The tests do not establish that every component finished in a match.

The T3 audit CSV and both T4 CSV files record timings and outcomes for individual games. Push and research times use seconds. The native JSON detail uses milliseconds. The package includes no saved games. No live service, opponent or Android app was changed.

Only this map, start and opponent were tested. The earlier game logs and replays are archived independently. The source archive includes the launch scripts, fixture, matched raw logs and verification records. It requires the original external Warzone engine and WSL environment.

- T3 Bastion SHA-256 `3ee3e6fd3bea90695a06841a11998ddf7a29170c9754a0b184274f5a196582bc`
- T4 revision 2 SHA-256 `52d8ddf1bf01e3114904bfd8d672e626e844d5942ef84ac2702bdde6ac06d14c`
- BFC script SHA-256 `d11a678a63e3fe4902adc76ebee0905c86d2f7091ef76f3c2386fd292ab87380`
- T4 first build SHA-256 `4e0e272525129c1b7fea0306196ae6b5942546f267b170be56469c65ebade97d`
