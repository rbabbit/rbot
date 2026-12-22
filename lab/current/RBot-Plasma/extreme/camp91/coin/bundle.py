import csv,collections,zipfile,shutil
from pathlib import Path
rows=list(csv.DictReader(open('games.csv')))
assert len(rows)==29 and len({(x['test'],x['seed']) for x in rows})==29
stats=collections.defaultdict(collections.Counter)
for x in rows:stats[x['choice']][x['result']]+=1
lines=['# RBot • Cannon 50/50 (local experiment)','',
'Built on RBot-Counter-Camp.js. In a cannon push, at least three visible cannon vehicles must stay within the first 56% of the route to the opposing base for six seconds. A single Math.random draw selects Brandox3 below 0.5 and Classic otherwise. No player names are used. A rocket-heavy formation or a sustained enemy defensive line can override the choice. The bot never draws again. After a cannon choice, only defensive clusters on the enemy half count for camping so forward bunkers do not cause a false switch. Heavy AA still takes priority.','',
'Brandox3 uses game 78 research priorities, replay lane and patrol coordinates with mobile repair crews, cannon upgrades and returns for repair below 75% HP. RBot keeps its opening, half-tracks and five rear repair facilities. The timing and movement adapt to current forces. This is an approximation. The opponent is the existing Brandox3-style practice script.','',
'## Local evidence','',
'Warzone 2100 4.7 headless skirmishes on RO_1v1Full_FIX under WSL. The local GDB harness loads the second bot and sets fixture seeds. The CSV lists replay header seeds. Starting positions alternate. Game settings were compared with the game 78 replay header, excluding room name. No online matches.','',
'The 25 mix runs were unforced. Long games were stopped after reaching at least 30 game minutes, with some running longer before the cutoff was applied. Unresolved games get no win credit. The two camp and two rocket checks are separate. A replay filename is the CSV index within its test folder. RBot is Player in the north or adaptive in the south.','',
'| Choice | Wins | Losses | Unresolved |','|---|---:|---:|---:|']
for name,s in stats.items():lines.append(f"| {name} | {s['winner']} | {s['loser']} | {s['unresolved']} |")
lines+=['','The selector-only check observed 4,993 Brandox3 and 5,007 Classic choices in 10,000 fresh trials with repeated updates. These are not game results.','',
'The reticuleWarning column flags native setReticuleStats assertions after the initial end report. Results use the last game report with a normal process exit. Native playback of mix/1, mix/7 and mix/23 reproduced all three end scoreboards. The separate pilot and forced-choice experiments are excluded. The two source files for the bot and opponent are mix.js and brand.js.']
Path('README.md').write_text('\n'.join(lines)+'\n')
assert Path('base.js').read_bytes()==Path('../../../RBot-Counter-Camp.js').read_bytes()
shutil.copyfile('mix.js','../../../RBot-Cannon-5050.js')
with zipfile.ZipFile('Cannon-5050.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
 for f in ['README.md','mix.js','brand.js','black.js','choice.inc','make.py','base.js','hashes','games.csv','selector.test.cjs','test.py','summary.py']:z.write(f)
 for x in rows:
  p=Path(x['test'])/x['index']
  z.write(p.with_suffix('.log'))
  if x['result']!='unresolved':z.write(p.with_suffix('.wzrp'))
with zipfile.ZipFile('Cannon-5050.zip') as z:assert not z.testzip()
print('\n'.join(lines[14:19]))
