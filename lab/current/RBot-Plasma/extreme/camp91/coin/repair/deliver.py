from pathlib import Path
import csv,zipfile,collections,shutil,hashlib
root=Path('../../../..')
def read(v):
 rows=list(csv.DictReader(open(v+'/scores.csv')))
 assert len(rows)==25 and len({x['seed'] for x in rows})==25
 assert all(x['result'] in ['winner','loser'] for x in rows)
 return rows
def wins(r):return sum(x['result']=='winner' for x in r)
def record(r):
 return str(wins(r))+'/'+str(len(r))
adv,bal=map(read,['advance','balanced'])
assert wins(adv)>=wins(bal)>=20
assert (root/'RBot-Cannon-5050.js').read_bytes()==Path('../mix.js').read_bytes()
for l in Path('final.sha256').read_text().splitlines():
 digest,name=l.split()
 assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest
warnings=[x['index'] for x in adv if x['warning']=='True']
stats=['# RBot Cannon 50/50 • local retest','',
'The first complete rebuild scored '+record(bal)+'. The revised column scored '+record(adv)+'. Every game reached an engine decision. No game-time cutoff, no score adjudication and no discarded losses. Each series is separate.','',
'| Style | North wins | South wins | Overall wins |','|---|---:|---:|---:|']
for name in ['Brandox3','Classic','Combined']:
 r=[x for x in adv if name=='Combined' or x['choice']==name]
 stats.append('| '+name+' | '+' | '.join([record([x for x in r if x['side']==side])for side in ['north','south']]+[record(r)])+' |')
stats+=['','## What changed','',
'In the older north loss at index 0 the patrol needed 74 units. It had 60 at 05:00 and 50 at 10:00. It waited until the 16:40 fallback. The old route also reversed the lateral lane at the northern spawn. The revised patrol reverses travel direction and preserves the lateral lane. It uses a timed smaller-group option, concentrated fire, grenadier support and mobile mechanics. Multiple changes were tested together, so the lane alone is not a proven cause.','',
'Classic previously held for its large plasma group and switched to fortress construction. In the old index 2 game it had five factories but only 16 units in the late phase at 40:00. The new cannon matchup keeps half-track production running, advances a column past the nearest contact, and uses up to five mobile mechanics plus the rear repair facilities. The Brandox3 branch follows recorded patrol positions and uses up to ten mechanics. The existing rocket, camp and heavy AA overrides remain available.','',
'## Verification','',
'Local Warzone 2100 4.7 headless skirmishes under WSL. The existing harness uses GDB to load the second AI and set fixture seeds 949000 through 949024. Starting sides alternate. Replay headers were compared with the original test series for map and match settings. RO_1v1Full_FIX, high power, full bases, T1, no scavengers, no alliances. The engine header seeds matched the prior series for '+str(sum(x['seed']==x['priorSeed'] for x in adv))+' of 25. The AI uses an independent coin toss. The opponent is the unchanged Brandox3 practice script based on game 78, not the human player.','',
'Each log recorded exactly one cannon choice. The separate selector check gave '+Path('draw.txt').read_text().strip()+'. These draws were not games. Forced branch pilots are excluded from the two series. The CSV time is match duration, push is the first coordinated push. Enemy heals count logged recoveries from below 70% to above 95%. Facilities are peak completed opponent repair centres.','',
'The native headless UI reported a setReticuleStats assertion after the first end report in the following final games (zero-based indices) '+str(warnings)+'. The warning remains in the engine. Those replays were independently played back and the end scoreboards matched. The CSV uses the final engine winner, droid kills and losses. File numbers match the index column. RBot is Player when north and adaptive when south.','',
'The archive contains both complete score tables and all 25 final native replays with their logs. Source scripts are provided for local use. The test harness depends on the existing local Warzone installation.']
for x in adv:
 p=Path('advance')/x['index']
 if x['warning']=='True':assert p.with_suffix('.playback').exists()
Path('Report.md').write_text('\n'.join(stats)+'\n')
target=root/'RBot-Cannon-5050-Advance.js'
shutil.copyfile('advance.js',target)
with zipfile.ZipFile('Cannon-Advance.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
 z.write(target,target.name)
 for f in ['Report.md','balanced/scores.csv','balanced.js','brand.js','coin.test.cjs','draw.txt','retest.py','audit.py','final.sha256','advance.js']:z.write(f)
 for f in Path('advance').iterdir():z.write(f)
with zipfile.ZipFile('Cannon-Advance.zip') as z:
 assert z.testzip()==None and len([f for f in z.namelist() if f.endswith('.wzrp')])==25
print('\n'.join(stats[:9]),warnings)
