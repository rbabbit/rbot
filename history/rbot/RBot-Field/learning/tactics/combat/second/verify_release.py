from experience import *
import collections,csv,zipfile
def verify(folder):
 code=Path(folder+'.js').read_bytes()
 net=read(folder+'.weights.json')
 assert code==render(net).encode()
 rows=[];units=collections.Counter()
 for i in range(28):
  f=Path(folder)/str(i)
  r=read(f.with_suffix('.json'));s=f.with_suffix('.log').read_text()
  rec=result(f.with_suffix('.log'),r['opp'],r['seed'])
  assert r['net']==net and all(r[k]==v for k,v in rec.items())
  report=json.JSONDecoder().raw_decode(re.findall('__REPORTextended__(.+)',s)[-1])[0]
  assert not report['game'].get('cheated')
  us=re.findall('^RBUNIT [0-9]+ (\\w+) (\\w+)',s.split('__REPORTextended__')[0],re.M)
  assert len(us)==report['playerData'][i%2]['droidsBuilt'],(i,len(us))
  assert all(z in ('HalfTrack','CyborgLegs') for b,z in us)
  units.update(us)
  rows.append(dict(**rec,halftracks=sum(z=='HalfTrack' for b,z in us),borgs=sum(z=='CyborgLegs' for b,z in us),orders=r['orders'],modes=r['modes'],sha256=digest(code)))
 print('Production',units)
 print('Wins',sum(r['win'] for r in rows),collections.Counter(r['opp'] for r in rows if r['win']))
 print('Orders',[sum(t) for t in zip(*(r['orders'] for r in rows))])
 return rows
def release(folder):
 rows=verify(folder)
 assert not qualifies([{'win':int(i<25)} for i in range(28)])
 assert qualifies(rows)
 code=Path(folder+'.js').read_bytes()
 with tempfile.TemporaryDirectory() as tmp:
  a=Path(tmp)/'active.js';orig=Path('parent.js').read_bytes()
  a.write_bytes(orig)
  assert promote(tmp,folder) and a.read_bytes()==code
  rollback(tmp);assert a.read_bytes()==orig
  assert promote(tmp,folder) and a.read_bytes()==code
 root=Path('simulated-vps');root.mkdir(exist_ok=True)
 if not (root/'active.js').exists():shutil.copyfile('parent.js',root/'active.js')
 assert promote(root,folder)
 with open('matches.csv','w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 with zipfile.ZipFile('RBot-Combat.wz','w',zipfile.ZIP_DEFLATED) as z:
  z.writestr('multiplay/skirmish/rbot_combat.js',code)
  z.writestr('multiplay/skirmish/rbot_combat.json',json.dumps(dict(AI=dict(js='rbot_combat.js',name='RBot',tip='Cobra half-tracks and cyborgs for RO 1v1 Full FIX'))))
 with zipfile.ZipFile('RBot-Replays.zip','w',zipfile.ZIP_DEFLATED) as z:
  z.write('matches.csv')
  for r in rows:
   i=r['id'];z.write(Path(folder)/f'{i}.wzrp',f"{i:02d}-{r['opp']}-slot{i%2}-{r['outcome']}.wzrp")
 with zipfile.ZipFile('RBot-Combat.wz') as z:assert z.read('multiplay/skirmish/rbot_combat.js')==code
 for name in ['RBot-Combat.wz','RBot-Replays.zip']:
  with zipfile.ZipFile(name) as z:assert z.testzip() is None
 print('Verified package and local rollback',digest(code))
if __name__=='__main__':release(sys.argv[1])
