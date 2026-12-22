from pathlib import Path
import time,json,csv,subprocess
def update():
 rows=[]
 for i in range(25):
  p=Path('rox')/f'{i}.log'
  s=p.read_text()
  if 'exited normally' not in s or not p.with_suffix('.wzrp').exists():continue
  a=json.JSONDecoder().raw_decode(s.split('__REPORTextended__')[-1])[0]
  rows.append((i,a['playerData'][i%2]['usertype'],a['gameTime']//1000))
 wins=sum(x[1]=='winner' for x in rows)
 Path('Original-results.txt').write_text(f'Original Advance vs BFC Rox: {wins} wins, {len(rows)-wins} losses, {25-len(rows)} pending. Original vs Blackzemheri 25/25.\n'+''.join(f'{i} {r} {t//60}:{t%60:02d}\n' for i,r,t in rows))
 return len(rows)
while update()<25:time.sleep(30)
subprocess.run(['python3','audit.py','rox'],check=True)
subprocess.run(['python3','evidence.py'],check=True)
