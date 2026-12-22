from pathlib import Path
import csv,zipfile,json,shutil
p=Path('counter')
r=list(csv.DictReader((p/'results.csv').open()))
assert len(r)==25 and len(set(x['fixture'] for x in r))==25 and len(set(x['replaySeed'] for x in r))==25
a=sum(x['result']=='winner' for x in r)
assert a>=20
assert Path('baseline.js').read_bytes()==Path('../../RBot-VTOL-Sweep.js').read_bytes()
def span(k):
 v=[x[k] for x in r]
 return min(v)+' to '+max(v)
def num(k):return sum(bool(int(x[k])) for x in r)
report=f"""# RBot counter-camp • local test

The revised build won {a} of 25 games against a scripted Blackzemheri-style opponent. The 25 scored replays and logs are under counter. Each file number corresponds to results.csv. RBot appears as adaptive or Player, and the opponent as black or Player, depending on the starting slot. The spawn column identifies RBot. The original VTOL Sweep file is unchanged.

Warzone 2100 4.7.0 ran locally under WSL in the headless skirmish harness. The harness loads a second AI and sets a fixture seed through GDB. The replay header seed is listed separately. Both positions alternate, starting with RBot in the north. The game options in every replay match 20261221_144239_multiplay_p13.wzrp except for the lobby name. RO_1v1Full_FIX, two players, full bases, T1, high power, no scavengers, no alliances or mods. There was no game time limit.

## What happened
- Camp detection at {span('siege')}. Push at {span('push')}. End at {span('duration')}.
- The opponent finished {span('enemyBunkers')} bunkers per game. It produced mechanics in {num('mechanics')} games. Native health increases near mechanics were logged in {num('unitsGainingHPNearMechanic')} games. This counts proximity, not attribution of every heal.
- RBot completed five repair facilities in {sum(x['fiveRepairBays']=='True' for x in r)} games. It produced half-track mortar vehicles in {num('mortars')} games. New wheeled units were recorded in {num('wheels')} games.
- AA detection appeared in {sum(bool(x['AA']) for x in r)} scored games. These games ended before the human's late artillery and AA concentrations. They measure early camp breaking.
- Replay 0 was played back with a native trace. The end scoreboard matched. At 12:30 to 12:40 the opponent's light cannon tank 160731 rose from 288 to 378 HP out of 712 near mechanics.

## Decisions and limitations
Six armed ground defences beyond 34% of the distance to the enemy base, remembered across fog for 75 seconds, trigger siege after 12 seconds. Five remembered dedicated AA contacts, two failed air probes, or six aircraft losses in nine seconds also trigger it. The decision lasts for the game. It uses visible contacts and own losses. A fortified opponent can trigger siege even if they also use rockets or cannons.

The opponent uses observed construction coordinates and timing, research order and unit designs. Movement, repairs, replacements, prerequisite research and recycling are scripted approximations. The source player used mobile repairs. No repair centres were added for them. This is one replay-derived test opponent, not a test against the human. Future tech and behaviour depend on survival, research and available space.

## Separate checks
Two unscored local drills forced an early air transition and relaxed the pad requirement. The other side built Cyclone AA. At 28:00 and 28:01, RBot saw 14 and 6 AA sites respectively with 16 bombers built. No mass sortie launched. Three in-progress bombers finished on each side after new orders stopped. The first half-track mortar finished about 27 seconds after detection in both drills. Four ground factories were online in each at the last sample. The probe folder contains those drills only.

A previous iteration without the single-aircraft probe also won 25 of 25, but spotted late AA after launch in drills. Its results are separate. Two unscored long calibration controls with VTOL Sweep were stopped after 100 game minutes without a decision. They do not establish a baseline win rate.
"""
Path('report.md').write_text(report)
shutil.copyfile('counter.js','../../RBot-Counter-Camp.js')
shutil.copyfile('black.js','../../Blackzemheri-Style.js')
with zipfile.ZipFile('Counter-Camp-local.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
 for name in ['counter.js','black.js','report.md','retest.sha256','probe.js','lateaa.js','audit.py','retest.py','trials.py','black.inc','plan.js','derive.py','siege.inc','finish.py','baseline.js','candidate/results.csv']:
  z.write(name)
 for folder in [p,Path('probe')]:
  for f in folder.iterdir():z.write(f)
with zipfile.ZipFile('Counter-Camp-local.zip') as z:assert not z.testzip()
