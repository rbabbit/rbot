import json,struct,shutil,zipfile,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
out=root/'profile'
arena=root.parent/'Arena'
name='RO_Duel_3'
for d in ['maps','autohost','multiplay/skirmish']:(out/d).mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(root.parents[1]/'lobby-rbot/2c-RO_1v1Full_FIX.wz') as z:
 data={k:z.read(k) for k in z.namelist() if k in ['level.json','struct.json','droid.json','feature.json','gam.json','game.map','ttypes.ttp']}
def edit(k,**kw):
 obj=json.loads(data[k]);obj.update(kw);data[k]=json.dumps(obj).encode()
m=data['game.map']
assert struct.unpack('<4sIII',m[:16])==(b'map ',40,37,150)
# Keep the original 37 columns and all gateways. A sealed island holds only a spare HQ.
w,h=64,150
def tile(x,y):
 if x<37:
  i=16+4*(y*37+x);return m[i:i+4]
 if x<=40:return struct.pack('<HH',71 if x==40 else 76,508)
 d=max(abs(x-53),abs(y-75))
 return struct.pack('<HH',*( (22,256) if d<5 else (71,256) if d==5 else (71,40) if d==6 else (18,40)))
data['game.map']=struct.pack('<4sIII',b'map ',40,w,h)+b''.join(tile(x,y) for y in range(h) for x in range(w))+m[16+4*37*h:]
edit('level.json',name=name,players=3,generator='RO Duel 3 builder')
edit('gam.json',ScrollMaxX=w,ScrollMaxY=h)
s=json.loads(data['struct.json'])['structures']
s.append(dict(id=1+max(o.get('id',0) for k in ['struct','feature','droid'] for o in next(v for v in json.loads(data[k+'.json']).values() if isinstance(v,list))),name='A0CommandCentre',position=[53*128,75*128],rotation=0,startpos=2))
edit('struct.json',structures=s)
with zipfile.ZipFile(out/'maps'/('3c-'+name+'.wz'),'w',zipfile.ZIP_DEFLATED) as z:
 for k,v in data.items():z.writestr('multiplay/maps/'+name+'/'+k,v)
cfg=json.loads((arena/'duel.json').read_text())
for i in range(3,9):del cfg['player_'+str(i)]
cfg['challenge'].update(name='RBot vs BFC Rox | Spectate',map=name,maxPlayers=3,openSpectatorSlots=9,spectatorHost=True)
assert not cfg['locked']['readybeforefull'] and 'ai' not in cfg['player_2']
(out/'autohost/duel3.json').write_text(json.dumps(cfg,indent=2))
ai=out/'multiplay/skirmish'
for f in (arena/'test/multiplay/skirmish').iterdir():
 if f.name.startswith('bfc_trainer') or f.name=='00_RBot.json':
  if f.is_dir():shutil.copytree(f,ai/f.name,dirs_exist_ok=True)
  else:shutil.copyfile(f,ai/f.name)
shutil.copyfile(root.parent/'Repair-25/RBot.js',ai/'rbot3.js')
assert hashlib.sha256((ai/'rbot3.js').read_bytes()).hexdigest()=='8c0bcfd31261a460de81528b82f16d58fec8d9054d742ff52edc900c5efd143d'
print('Built',name)
