# RBot Cannon 50/50 CounterRox

Local Warzone 2100 4.7 headless skirmishes. This separate build uses the earlier mobile Cobra column for detected rocket forces. It retains the siege override and cannon coin flip. These games exercised rocket and siege responses. They do not establish the new build's record against a human or against Brandox3.

| Opponent | North | South | Total | Median duration |
| --- | --- | --- | --- | --- |
| BFC Trainer Rox | 13/13 | 11/12 | 24/25 | 17:48 |
| Blackzemheri-style script | 13/13 | 12/12 | 25/25 | 17:18 |

All 50 games finished naturally. No time limits, restarts or score adjudication. The 49 wins took 16:21 to 20:03. The BFC defeat in rox/13.wzrp lasted 81:30. RBot repeatedly sent replacements into a superior army. The BFC script logged dumbResearch exceptions during this loss and the engine reported three structureBuild assertions. No such warnings appeared in the revised wins.

Both opponents are scripts. Blackzemheri is a replay-derived approximation. Test map RO_1v1Full_FIX, T1, full bases, high power, Medium, no alliances or scavengers. The local GDB harness loads a script into the first slot. Fixture seeds 949000 to 949024, alternating sides. The evidence files give actual replay seeds and the earlier Brandox3 series seed in priorSeed. Replays label RBot as Player in the north (even indexes) and adaptive in the south (odd indexes). The two pilot games and other trials are separate.

All 50 logs show five RBot repair centres. In every BFC match RBot recorded damaged units returning to at least 96% HP and firing again. The siege branch issues repair orders without the same FIXED and REFIRE telemetry. Zeros in those columns for camp do not measure actual repairs. NEAR_MECH is opponent telemetry.

Native offline playback matched both end scoreboards for rox/0, rox/1, rox/13 and camp/0, including the long loss. The local 90-minute hosted-game setting is separate from these uncapped offline tests.
