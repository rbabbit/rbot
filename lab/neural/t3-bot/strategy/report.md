# T3 strategic learning test

Local headless Warzone 2100 4.7.0 against BFC, full T1 bases, RO_1v1Full_FIX. The same T3 neural weights and opponent were used in each match. Each result entered memory before the next plan was selected.

| Game | Opening mix | Result | Game time | Enemy units destroyed | Own units lost | Enemy buildings destroyed |
|---|---|---|---:|---:|---:|---:|
| 1 | 56% Cannon + 44% Flame | Loss | 10m 42s | 9 | 275 | 0 |
| 2 | 100% Rocket | Loss | 12m 39s | 68 | 323 | 0 |
| 3 | 100% Machine Gun | Loss | 17m 45s | 82 | 626 | 0 |

The combined kill-to-loss ratio was 0.130. The same neural parent without this layer recorded 0.179 over 2 earlier matches. This comparison is descriptive. These are small, unpaired samples on one map with a changing policy.

The verified logs contain 1,523 delayed forecasts compared with subsequent observations. The current memory recommends 100% Mortars for a future match. That recommendation has not been played.

## Game 1

Opening target was 56% Cannon + 44% Flame. The native game recorded 231 armed units produced.

Cannon 126, Flame 67, Machine Gun 38.

At 271.5 seconds the largest adjustment was to 75% Cannon + 25% Flame.
Of the decisions that differed from the lower-level neural choice, the engine confirmed completion of 93 vehicle orders, 68 cyborg orders and 14 research projects.
The controller recorded 155 distinct visible armed enemies. Native telemetry showed 220 units moving and 164 with a firing timestamp.

Of 40 accepted armed production orders outside the opening weapon families, 39 had no planned family among the legal, affordable choices for that factory. This measures orders, including ones still unfinished when the match ended.

## Game 2

Opening target was 100% Rocket. The native game recorded 282 armed units produced.

Rocket 139, Machine Gun 133, Flame 6, Cannon 3, Mortars 1.

At 0.2 seconds the largest adjustment was to 100% Rocket.
Of the decisions that differed from the lower-level neural choice, the engine confirmed completion of 29 vehicle orders, 24 cyborg orders and 13 research projects.
The controller recorded 223 distinct visible armed enemies. Native telemetry showed 276 units moving and 264 with a firing timestamp.

Of 146 accepted armed production orders outside the opening weapon families, 146 had no planned family among the legal, affordable choices for that factory. This measures orders, including ones still unfinished when the match ended.

If the preceding result alone had been changed to a win, with the same combat scores and sightings, the selector would have chosen 56% Cannon + 44% Flame. This is a decision check, not a played game.

## Game 3

Opening target was 100% Machine Gun. The native game recorded 566 armed units produced.

Machine Gun 566.

At 0.2 seconds the largest adjustment was to 100% Machine Gun.
Of the decisions that differed from the lower-level neural choice, the engine confirmed completion of 66 vehicle orders, 66 cyborg orders and 17 research projects.
The controller recorded 276 distinct visible armed enemies. Native telemetry showed 564 units moving and 538 with a firing timestamp.

Of 0 accepted armed production orders outside the opening weapon families, 0 had no planned family among the legal, affordable choices for that factory. This measures orders, including ones still unfinished when the match ended.

If the preceding result alone had been changed to a win, with the same combat scores and sightings, the selector would have chosen 69% Rocket + 31% Machine Gun. This is a decision check, not a played game.
