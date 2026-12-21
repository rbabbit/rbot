import json,re,collections
from pathlib import Path
c=json.loads(Path('checkpoint.json').read_text())
g=c['games']
print('updates',len(g),'versions used',max((r['version'] for r in g),default=0),'wins',sum(r['win'] for r in g))
for k in ['bfc_trainer','flame','gap','air','turtle']:
 print(k,' '.join(str(sum(t['win'] for t in g if t['opp']==k and t['policy']==a))+'/'+str(sum(t['opp']==k and t['policy']==a for t in g)) for a in range(3)))
print('pending',[(int(f.stem),int((re.findall(r'gameTime: (\d+)',f.read_text(errors='replace')) or [0])[-1])//1000) for f in Path('training').glob('*.log') if int(f.stem) not in {r['id'] for r in g}][:14])
print('eval',len(list(Path('.').glob('test_*/*.json'))))
