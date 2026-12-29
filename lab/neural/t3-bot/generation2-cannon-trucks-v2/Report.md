# T3 Cannon Trucks vs BFC Trainer Rox

**0 wins, 10 losses, 0 draws** in ten scored matches. T3 killed 1317 units, lost 3563 and destroyed 0 enemy structures.

Warzone 2100 4.7.0 ran headless on RO_1v1Full_FIX with full bases, T1, Medium, full-map information and a 90-minute game limit. T3 started in the north and the original BFC Trainer Rox in the south. The opponent files matched their recorded checksums. The ten replays have distinct seeds. T3 used the same frozen Cannon Field weights throughout. No results went into training.

## Opening

- All ten games started with four constructors. Five factories queued 11 more. T3 first had 15 live trucks at 0:33.5.
- Eleven builders completed ten hardcrete wall tiles, a three-tile gate and two cannon hardpoints. The line was complete at 1:09.5. The first combat order went out at 1:09.5, and the first combat unit rolled out at 1:26.9.
- Four of the fifteen trucks were assigned to repair centres. Once research finished, four started at once and one built the fifth. Every match had all five ready by 2:21.5. Each centre sits three tiles from its factory centre along the direction of travel, offset one or two tiles sideways to leave the exit open.
- In 10/10 games a retreat after a fortification hit was verified by both a replay move packet and at least three tiles of observed rearward movement. In 10/10 the same truck later received a verified work order and its site reached completion. These are conservative counts, excluding grouped packets and unobserved movement.

Across the ten games, the engine recorded 171 successful structure repairs after the opening and 146 replacements on the original line. The replay checks confirmed 160 returns to productive work after withdrawal. The counts refer to events, so a single worker can contribute several.

## Match results

| Game | T3 / Rox | Result | Time | Kills / losses | Healed | Withdrawals | Follow-ups | Repairs | Rebuilt tiles |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | Green / Cyan | Loss | 26:18 | 112 / 363 | 121 | 53 | 25 | 28 | 17 |
| 2 | Blue / Pink | Loss | 28:33 | 135 / 381 | 103 | 55 | 13 | 21 | 13 |
| 3 | Blue / Cyan | Loss | 21:30 | 171 / 309 | 117 | 30 | 4 | 9 | 10 |
| 4 | Black / Orange | Loss | 24:00 | 119 / 349 | 141 | 43 | 7 | 6 | 15 |
| 5 | Orange / Yellow | Loss | 25:18 | 132 / 365 | 126 | 58 | 17 | 17 | 8 |
| 6 | Orange / Blue | Loss | 24:36 | 115 / 350 | 109 | 40 | 8 | 11 | 16 |
| 7 | Grey / Yellow | Loss | 28:36 | 121 / 375 | 117 | 48 | 28 | 28 | 15 |
| 8 | Purple / Blue | Loss | 22:54 | 142 / 330 | 138 | 67 | 19 | 15 | 18 |
| 9 | Grey / Red | Loss | 30:42 | 135 / 406 | 111 | 42 | 27 | 29 | 21 |
| 10 | Yellow / Orange | Loss | 23:15 | 135 / 335 | 118 | 47 | 12 | 7 | 13 |

Withdrawals and follow-ups count events. A truck may retreat several times in a game. A follow-up is the first completed job for the same truck after shelter and clearance, before its next retreat. Repairs count restored structures after all five centres were first active. Rebuilt tiles count replacement builds on the original line. Healed counts distinct combat units gaining health beside the same centre on consecutive half-second samples, excluding mobile and automatic repair.

## Replay examples

- Game 1, truck 160009. The wall took fire at 6:40.3. The truck withdrew from (16, 27) to (15, 17) by 6:50.0. It received a repair order at 7:06.0 and finished at (13, 29) at 7:20.0.
- Game 2, truck 160007. The wall took fire at 13:31.9. The truck withdrew from (17, 24) to (15, 17) by 13:46.0. It received a repair order at 14:04.0 and finished at (9, 19) at 14:08.5.
- Game 3, truck 160551. The wall took fire at 16:28.0. The truck withdrew from (15, 23) to (15, 17) by 16:34.0. It received a build order at 17:01.5 and finished at (17, 27) at 17:36.0.
- Game 4, truck 160011. The wall took fire at 5:46.3. The truck withdrew from (18, 23) to (19, 17) by 5:52.5. It received a repair order at 10:11.0 and finished at (26, 22) at 10:20.5.
- Game 5, truck 160007. The wall took fire at 14:58.8. The truck withdrew from (9, 21) to (8, 14) by 15:06.5. It received a repair order at 15:34.0 and finished at (8, 22) at 15:43.5.
- Game 6, truck 160015. The wall took fire at 5:43.7. The truck withdrew from (9, 22) to (7, 14) by 5:51.5. It received a repair order at 10:28.5 and finished at (8, 22) at 10:42.0.
- Game 7, truck 160015. The wall took fire at 5:50.0. The truck withdrew from (9, 25) to (7, 14) by 5:59.5. It received a repair order at 10:11.5 and finished at (12, 22) at 10:21.5.
- Game 8, truck 160015. The wall took fire at 11:34.9. The truck withdrew from (18, 25) to (20, 12) by 11:46.0. It received a repair order at 14:38.5 and finished at (19, 22) at 14:48.5.
- Game 9, truck 160009. The wall took fire at 6:02.2. The truck withdrew from (25, 21) to (23, 16) by 6:09.5. It received a repair order at 10:22.0 and finished at (26, 22) at 10:30.0.
- Game 10, truck 160543. The wall took fire at 17:23.0. The truck withdrew from (14, 26) to (14, 13) by 17:35.5. It received a repair order at 22:32.0 and finished at (13, 13) at 22:34.0.

## Scope and files

The opening is fixed. Live orders, health, research, construction state, route safety and nearby enemy weapon ranges guide individual assignments. The learned policy can still invest in field positions after the opening. Engineers can still die under sustained fire. Only the north full-base matchup was tested.

An earlier development pilot lost. It exposed premature returns between volleys. The scored build adds a nine-second cooldown on ground within enemy range and keeps idle trucks in shelter for useful assignments. The pilot is excluded from the ten rows.

The replay archive includes the map. Use the Warzone 2100 4.7 replay viewer. In games.csv, seconds measures match length and the opening event times are in milliseconds. The source archive includes the playable bot, source, fixture, per-game audits and raw logs. The engine installation is external.

T3 SHA-256 `f91f00627ef717ff59d1168e1b772c9225845a8af6b90e30d39912237d527c81`
BFC main script SHA-256 `d11a678a63e3fe4902adc76ebee0905c86d2f7091ef76f3c2386fd292ab87380`
